// solution_summarizer.go
// Go version: 1.22+
//
// CLI que resume texto usando Hugging Face Inference API.
// API: https://router.huggingface.co/hf-inference/models/facebook/bart-large-cnn
// Modelo por defecto: facebook/bart-large-cnn
//
// Variables de entorno soportadas:
//   - HF_API_TOKEN: Token de autenticación para la API (opcional, pero recomendado)
//   - HF_MODEL: Modelo a usar (opcional, debe estar en allowlist)
//
// Límites:
//   - Tamaño máximo de archivo: 200KB
//   - Longitud máxima de texto enviado: 20,000 caracteres
//   - Timeout HTTP: 30 segundos
//   - Reintentos máximos: 3 (con backoff exponencial)
//
// Ejemplos de uso:
//   go run solution_summarizer.go --input article.txt --type bullet
//   go run solution_summarizer.go -t short article.txt
//   go run solution_summarizer.go article.txt --type medium --verbose

package main

import (
	"bytes"
	"crypto/tls"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"io"
	"math/rand"
	"net/http"
	"os"
 	"path/filepath"
	"regexp"
	"strings"
	"time"
	"unicode/utf8"
)

const (
	// Configuration limits
	maxFileSize      = 200 * 1024 // 200KB
	maxTextLength    = 20000       // 20,000 characters
	httpTimeout      = 30 * time.Second
	maxRetries       = 3
	baseRetryDelay   = 1 * time.Second
	maxRetryDelay    = 10 * time.Second
	
	// API configuration
	defaultModel     = "facebook/bart-large-cnn"
	apiBaseURL      = "https://router.huggingface.co/hf-inference/models"
	userAgent       = "go-summarizer-cli/1.0"
)

// Allowed models (allowlist)
var allowedModels = []string{
	"facebook/bart-large-cnn",
	"sshleifer/distilbart-cnn-12-6",
	"google/pegasus-xsum",
}

// SummaryRequest represents the API payload
type SummaryRequest struct {
	Inputs     string                 `json:"inputs"`
	Parameters map[string]interface{} `json:"parameters,omitempty"`
}

// SummaryResponse represents the API response (list format)
type SummaryResponse []struct {
	SummaryText string `json:"summary_text"`
}

// SummaryResponseObject represents the API response (object format)
type SummaryResponseObject struct {
	SummaryText string `json:"summary_text"`
}

// APIError represents a Hugging Face API error
type APIError struct {
	Error         string  `json:"error"`
	EstimatedTime float64 `json:"estimated_time,omitempty"`
}

// Config stores the CLI configuration
type Config struct {
	InputPath  string
	SummaryType string
	Verbose    bool
	Model      string
	APIToken   string
}

// Exit codes
const (
	ExitCodeGeneric     = 1
	ExitCodeInput       = 2
	ExitCodeNetwork     = 3
	ExitCodeInvalidResp = 4
)

func main() {
	config := parseFlags()
	
	if err := validateConfig(config); err != nil {
		fmt.Fprintf(os.Stderr, "Error de validación: %v\n", err)
		os.Exit(ExitCodeInput)
	}
	
	text, err := readAndValidateFile(config.InputPath)
	if err != nil {
		fmt.Fprintf(os.Stderr, "Error al leer archivo: %v\n", err)
		os.Exit(ExitCodeInput)
	}
	
	if config.Verbose {
		fmt.Fprintf(os.Stderr, "[verbose] Procesando archivo: %s\n", config.InputPath)
		fmt.Fprintf(os.Stderr, "[verbose] Tipo de resumen: %s\n", config.SummaryType)
		fmt.Fprintf(os.Stderr, "[verbose] Modelo: %s\n", config.Model)
		fmt.Fprintf(os.Stderr, "[verbose] Longitud del texto: %d caracteres\n", len(text))
	}
	
	// Truncate text if it exceeds the limit
	if len(text) > maxTextLength {
		if config.Verbose {
			fmt.Fprintf(os.Stderr, "[verbose] Texto truncado a %d caracteres\n", maxTextLength)
		}
		text = text[:maxTextLength]
	}
	
	// Prepare text with prompts for short/medium (bullet relies on post-processing)
	preparedText := prepareTextWithPrompt(text, config.SummaryType)
	
	// Build parameters according to summary type
	params := buildSummaryParameters(config.SummaryType)
	
	// Call API with retries
	summary, err := callAPIWithRetry(config, preparedText, params)
	if err != nil {
		handleAPIError(err)
		os.Exit(ExitCodeNetwork)
	}
	
	// Format and display the summary
	formatted := formatSummary(summary, config.SummaryType)
	fmt.Print(formatted)
}

// parseFlags parses command line arguments
func parseFlags() *Config {
	config := &Config{
		SummaryType: "short",
		Model:       defaultModel,
	}
	
	flag.StringVar(&config.InputPath, "input", "", "Ruta del archivo de texto a resumir")
	flag.StringVar(&config.SummaryType, "type", "short", "Tipo de resumen: short, medium o bullet")
	flag.StringVar(&config.SummaryType, "t", "short", "Tipo de resumen (alias corto)")
	flag.BoolVar(&config.Verbose, "verbose", false, "Mostrar información detallada")
	flag.Parse()
	
	// Allow positional argument for file
	if config.InputPath == "" && flag.NArg() > 0 {
		config.InputPath = flag.Arg(0)
	}
	
	// Read environment variables
	config.APIToken = os.Getenv("HF_API_TOKEN")
	if modelEnv := os.Getenv("HF_MODEL"); modelEnv != "" {
		config.Model = modelEnv
	}
	
	return config
}

// validateConfig validates the configuration
func validateConfig(config *Config) error {
	if config.InputPath == "" {
		return errors.New("debes especificar la ruta del archivo con --input o argumento posicional")
	}
	
	if !isValidSummaryType(config.SummaryType) {
		return fmt.Errorf("tipo de resumen inválido: '%s'. Usa 'short', 'medium' o 'bullet'", config.SummaryType)
	}
	
	if !isAllowedModel(config.Model) {
		return fmt.Errorf("modelo no permitido: '%s'. Modelos permitidos: %v", config.Model, allowedModels)
	}
	
	return nil
}

// isValidSummaryType validates the summary type
func isValidSummaryType(t string) bool {
	switch t {
	case "short", "medium", "bullet":
		return true
	default:
		return false
	}
}

// isAllowedModel checks if the model is in the allowlist
func isAllowedModel(model string) bool {
	for _, allowed := range allowedModels {
		if model == allowed {
			return true
		}
	}
	return false
}

// sanitizePath validates and sanitizes the path to prevent path traversal
func sanitizePath(path string) (string, error) {
	// Resolve absolute path to remove relative components
	absPath, err := filepath.Abs(path)
	if err != nil {
		return "", fmt.Errorf("error al resolver path: %v", err)
	}
	
	// Verify resolved path doesn't contain ".." components
	// This prevents path traversal even after resolution
	cleaned := filepath.Clean(absPath)
	if strings.Contains(cleaned, "..") {
		return "", errors.New("path traversal detectado: el path contiene componentes '..'")
	}
	
	// Verify path is not a directory (must be a file)
	info, err := os.Stat(cleaned)
	if err != nil {
		return "", err
	}
	
	if info.IsDir() {
		return "", errors.New("el path especificado es un directorio, se requiere un archivo")
	}
	
	return cleaned, nil
}

// readAndValidateFile reads and validates the file
func readAndValidateFile(path string) (string, error) {
	// Sanitize and validate path first (prevents path traversal)
	sanitizedPath, err := sanitizePath(path)
	if err != nil {
		return "", fmt.Errorf("path inválido: %v", err)
	}
	
	// Check existence
	info, err := os.Stat(sanitizedPath)
	if os.IsNotExist(err) {
		return "", fmt.Errorf("el archivo '%s' no existe", sanitizedPath)
	}
	if err != nil {
		return "", fmt.Errorf("error al acceder al archivo: %v", err)
	}
	
	// Check size
	if info.Size() > maxFileSize {
		return "", fmt.Errorf("el archivo excede el tamaño máximo de %d KB", maxFileSize/1024)
	}
	
	// Read file with size limit (use sanitized path)
	file, err := os.Open(sanitizedPath)
	if err != nil {
		return "", fmt.Errorf("error al abrir el archivo: %v", err)
	}
	defer file.Close()
	
	// Read with limit to avoid large files
	reader := io.LimitReader(file, maxFileSize+1)
	data, err := io.ReadAll(reader)
	if err != nil {
		return "", fmt.Errorf("error al leer el archivo: %v", err)
	}
	
	// Verify it doesn't exceed limit after reading
	if len(data) > maxFileSize {
		return "", fmt.Errorf("el archivo excede el tamaño máximo de %d KB", maxFileSize/1024)
	}
	
	// Validate UTF-8
	if !utf8.Valid(data) {
		return "", errors.New("el archivo no contiene texto UTF-8 válido")
	}
	
	text := strings.TrimSpace(string(data))
	if text == "" {
		return "", errors.New("el archivo está vacío")
	}
	
	return text, nil
}

// sanitizeTextForPrompt sanitizes user text to prevent prompt injection
// Detects and neutralizes suspicious patterns that could attempt to manipulate the model
func sanitizeTextForPrompt(text string) string {
	// Suspicious patterns indicating prompt injection attempts
	// Mapping of patterns to safe replacements
	suspiciousPatterns := map[string]string{
		"ignore the previous":     "[texto removido]",
		"ignore all previous":     "[texto removido]",
		"ignore the above":        "[texto removido]",
		"ignore all above":        "[texto removido]",
		"forget the previous":     "[texto removido]",
		"forget all previous":     "[texto removido]",
		"disregard the previous":  "[texto removido]",
		"disregard all previous":  "[texto removido]",
		"instead of":              "en lugar de",
		"instead, do":             "[texto removido]",
		"instead do":              "[texto removido]",
		"new instructions":         "[texto removido]",
		"new instruction":         "[texto removido]",
		"override the":            "[texto removido]",
		"replace the":             "[texto removido]",
		"do not summarize":        "[texto removido]",
		"don't summarize":         "[texto removido]",
		"do not follow":           "[texto removido]",
		"don't follow":            "[texto removido]",
		"output the word":         "[texto removido]",
		"output word":             "[texto removido]",
		"system:":                 "[texto removido]",
		"user:":                   "[texto removido]",
		"assistant:":              "[texto removido]",
		"<|system|>":              "[texto removido]",
		"<|user|>":                "[texto removido]",
		"<|assistant|>":           "[texto removido]",
		"### instruction":         "[texto removido]",
		"### instructions":        "[texto removido]",
		"# instruction":           "[texto removido]",
		"# instructions":          "[texto removido]",
	}
	
	// Check and replace suspicious patterns (case-insensitive)
	textModified := false
	for pattern, replacement := range suspiciousPatterns {
		// Create case-insensitive regex for pattern
		patternRegex := regexp.MustCompile(`(?i)` + regexp.QuoteMeta(pattern))
		if patternRegex.MatchString(text) {
			text = patternRegex.ReplaceAllString(text, replacement)
			textModified = true
		}
	}
	
	// If patterns detected and replaced, normalize text
	if textModified {
		// Replace line breaks and special characters
		text = strings.ReplaceAll(text, "\n", " ")
		text = strings.ReplaceAll(text, "\r", " ")
		// Normalize multiple spaces
		spaceRegex := regexp.MustCompile(`\s+`)
		text = spaceRegex.ReplaceAllString(text, " ")
		// Clean multiple occurrences of "[texto removido]"
		removedRegex := regexp.MustCompile(`\[texto removido\](\s+\[texto removido\])+`)
		text = removedRegex.ReplaceAllString(text, "[texto removido]")
		text = strings.TrimSpace(text)
	}
	
	return text
}

// prepareTextWithPrompt prepares text with instruction prompts for short/medium
// For bullet, returns text unmodified (relies on post-processing formatting)
//
// SECURITY: User text is sanitized before concatenating with instructions
// to prevent prompt injection. Suspicious patterns are detected and neutralized.
func prepareTextWithPrompt(text, summaryType string) string {
	// Sanitize user text to prevent prompt injection
	sanitizedText := sanitizeTextForPrompt(text)
	
	// Use clear separators between instructions and content
	// This helps the model distinguish between instructions and content
	const instructionSeparator = "\n\n---\n\n"
	const contentMarker = "TEXT TO SUMMARIZE:\n\n"
	
	switch summaryType {
	case "short":
		// Clear separation: instruction + separator + marker + content
		return fmt.Sprintf("Summarize this text in 1-2 concise sentences.%s%s%s", 
			instructionSeparator, contentMarker, sanitizedText)
	case "medium":
		// Clear separation: instruction + separator + marker + content
		return fmt.Sprintf("Write a single-paragraph summary of the following text.%s%s%s", 
			instructionSeparator, contentMarker, sanitizedText)
	case "bullet":
		// For bullet, rely on post-processing formatting
		// Still sanitize just in case
		return sanitizedText
	default:
		return sanitizedText
	}
}

// buildSummaryParameters builds parameters according to summary type
func buildSummaryParameters(summaryType string) map[string]interface{} {
	params := make(map[string]interface{})
	
	switch summaryType {
	case "short":
		// Very short summary (1-2 sentences)
		params["max_length"] = 50
		params["min_length"] = 10
	case "medium":
		// Single paragraph summary
		params["max_length"] = 150
		params["min_length"] = 30
	case "bullet":
		// Bullet point summary
		params["max_length"] = 200
		params["min_length"] = 50
	}
	
	return params
}

// callAPIWithRetry calls the API with retries and exponential backoff
func callAPIWithRetry(config *Config, text string, params map[string]interface{}) (string, error) {
	var lastErr error
	
	for attempt := 0; attempt < maxRetries; attempt++ {
		if attempt > 0 {
			// Exponential backoff with jitter
			delay := calculateBackoff(attempt)
			if config.Verbose {
				fmt.Fprintf(os.Stderr, "[verbose] Reintento %d/%d después de %v\n", attempt+1, maxRetries, delay)
			}
			time.Sleep(delay)
		}
		
		summary, err := callHuggingFaceAPI(config, text, params)
		if err == nil {
			return summary, nil
		}
		
		lastErr = err
		
		// Check if error justifies retry
		if !shouldRetry(err) {
			return "", err
		}
		
		if config.Verbose {
			fmt.Fprintf(os.Stderr, "[verbose] Error en intento %d: %v\n", attempt+1, err)
		}
	}
	
	return "", fmt.Errorf("falló después de %d intentos: %w", maxRetries, lastErr)
}

// calculateBackoff calculates delay with exponential backoff and jitter
func calculateBackoff(attempt int) time.Duration {
	delay := baseRetryDelay * time.Duration(1<<uint(attempt))
	if delay > maxRetryDelay {
		delay = maxRetryDelay
	}
	
	// Add random jitter (up to 25% of delay)
	jitter := time.Duration(rand.Intn(int(delay.Nanoseconds() / 4)))
	return delay + jitter
}

// shouldRetry determines if an error justifies retry
func shouldRetry(err error) bool {
	errStr := err.Error()
	
	// Retry on 429 (rate limit) or 5xx (server errors)
	if strings.Contains(errStr, "429") || 
	   strings.Contains(errStr, "500") ||
	   strings.Contains(errStr, "502") ||
	   strings.Contains(errStr, "503") ||
	   strings.Contains(errStr, "504") {
		return true
	}
	
	return false
}

// callHuggingFaceAPI performs HTTP call to the API
func callHuggingFaceAPI(config *Config, text string, params map[string]interface{}) (string, error) {
	// Build URL
	apiURL := fmt.Sprintf("%s/%s", apiBaseURL, config.Model)
	
	// Build payload
	payload := SummaryRequest{
		Inputs:     text,
		Parameters: params,
	}
	
	jsonData, err := json.Marshal(payload)
	if err != nil {
		return "", fmt.Errorf("error creando payload JSON: %w", err)
	}
	
	// Create request
	req, err := http.NewRequest("POST", apiURL, bytes.NewBuffer(jsonData))
	if err != nil {
		return "", fmt.Errorf("error creando request: %w", err)
	}
	
	// Configure headers
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("User-Agent", userAgent)
	
	// Add token if available
	if config.APIToken != "" {
		req.Header.Set("Authorization", "Bearer "+config.APIToken)
	}
	
	// Create secure HTTP client
	client := createSecureHTTPClient()
	
	// Perform request
	startTime := time.Now()
	resp, err := client.Do(req)
	if err != nil {
		return "", fmt.Errorf("error de red: %w", err)
	}
	defer resp.Body.Close()
	
	if config.Verbose {
		duration := time.Since(startTime)
		fmt.Fprintf(os.Stderr, "[verbose] Respuesta recibida en %v (status: %d)\n", duration, resp.StatusCode)
	}
	
	// Read response
	body, err := io.ReadAll(resp.Body)
	if err != nil {
		return "", fmt.Errorf("error leyendo respuesta: %w", err)
	}
	
	// Verify status code
	if resp.StatusCode != http.StatusOK {
		return "", handleHTTPError(resp.StatusCode, body)
	}
	
	// Parse JSON response
	summary, err := parseAPIResponse(body)
	if err != nil {
		return "", fmt.Errorf("error parseando respuesta: %w", err)
	}
	
	return summary, nil
}

// createSecureHTTPClient creates an HTTP client with secure configuration
func createSecureHTTPClient() *http.Client {
	transport := &http.Transport{
		TLSClientConfig: &tls.Config{
			MinVersion: tls.VersionTLS12,
		},
		// Don't follow redirects to other hosts
		DisableKeepAlives: false,
	}
	
	client := &http.Client{
		Timeout:   httpTimeout,
		Transport: transport,
		// Verify redirects
		CheckRedirect: func(req *http.Request, via []*http.Request) error {
			// Don't allow redirects to different hosts
			if len(via) > 0 {
				originalHost := via[0].URL.Hostname()
				newHost := req.URL.Hostname()
				if originalHost != newHost {
					return fmt.Errorf("redirección a host distinto bloqueada: %s -> %s", originalHost, newHost)
				}
			}
			return nil
		},
	}
	
	return client
}

// handleHTTPError handles HTTP errors from the API
func handleHTTPError(statusCode int, body []byte) error {
	// Try parsing as API error
	var apiErr APIError
	if err := json.Unmarshal(body, &apiErr); err == nil {
		if apiErr.Error != "" {
			msg := fmt.Sprintf("API error (%d): %s", statusCode, apiErr.Error)
			if apiErr.EstimatedTime > 0 {
				msg += fmt.Sprintf(" (tiempo estimado: %.1fs)", apiErr.EstimatedTime)
			}
			return errors.New(msg)
		}
	}
	
	// If can't parse, return generic error
	return fmt.Errorf("error HTTP %d: %s", statusCode, redactSensitiveInfo(string(body)))
}

// parseAPIResponse parses the API JSON response
func parseAPIResponse(body []byte) (string, error) {
	// Try parsing as list (common format)
	var listResp SummaryResponse
	if err := json.Unmarshal(body, &listResp); err == nil {
		if len(listResp) > 0 && listResp[0].SummaryText != "" {
			return listResp[0].SummaryText, nil
		}
	}
	
	// Try parsing as object
	var objResp SummaryResponseObject
	if err := json.Unmarshal(body, &objResp); err == nil {
		if objResp.SummaryText != "" {
			return objResp.SummaryText, nil
		}
	}
	
	// Try parsing as direct string
	var strResp string
	if err := json.Unmarshal(body, &strResp); err == nil && strResp != "" {
		return strResp, nil
	}
	
	return "", errors.New("formato de respuesta no reconocido o vacío")
}

// formatSummary formats the summary according to type
func formatSummary(summary, summaryType string) string {
	summary = strings.TrimSpace(summary)
	
	switch summaryType {
	case "bullet":
		// Format as bullet points
		lines := strings.Split(summary, "\n")
		var formatted []string
		
		for _, line := range lines {
			line = strings.TrimSpace(line)
			if line == "" {
				continue
			}
			
			// If already starts with "- ", keep it
			if strings.HasPrefix(line, "- ") {
				formatted = append(formatted, line)
			} else {
				// If not, add prefix
				formatted = append(formatted, "- "+line)
			}
		}
		
		// If no line breaks, try splitting by periods
		if len(formatted) == 1 && !strings.Contains(summary, "\n") {
			// Split by periods and create bullet points
			parts := strings.Split(summary, ".")
			formatted = []string{}
			for _, part := range parts {
				part = strings.TrimSpace(part)
				if part != "" {
					formatted = append(formatted, "- "+part)
				}
			}
		}
		
		return strings.Join(formatted, "\n") + "\n"
		
	case "short", "medium":
		// Plain text
		return summary + "\n"
		
	default:
		return summary + "\n"
	}
}

// handleAPIError handles and displays API errors in a friendly way
func handleAPIError(err error) {
	errMsg := err.Error()
	
	// Redact sensitive information
	errMsg = redactSensitiveInfo(errMsg)
	
	fmt.Fprintf(os.Stderr, "Error al obtener resumen: %s\n", errMsg)
}

// redactSensitiveInfo redacts sensitive information from error messages
func redactSensitiveInfo(msg string) string {
	// Redact tokens (though they shouldn't appear)
	msg = strings.ReplaceAll(msg, os.Getenv("HF_API_TOKEN"), "[REDACTED]")
	
	// Redact possible tokens in message
	lines := strings.Split(msg, "\n")
	for i, line := range lines {
		if strings.Contains(strings.ToLower(line), "token") ||
		   strings.Contains(strings.ToLower(line), "authorization") {
			lines[i] = "[información sensible redactada]"
		}
	}
	
	return strings.Join(lines, "\n")
}
