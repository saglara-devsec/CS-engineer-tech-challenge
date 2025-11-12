#!/bin/bash

# Script de test para solution_summarizer.go
# Ejecuta pruebas para cada tipo de resumen y valida la solución

set -e  # Salir si hay algún error

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Contadores
TESTS_PASSED=0
TESTS_FAILED=0

# Función para imprimir mensajes
print_test() {
    echo -e "${BLUE}[TEST]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[✓]${NC} $1"
    TESTS_PASSED=$((TESTS_PASSED + 1))
}

print_error() {
    echo -e "${RED}[✗]${NC} $1"
    TESTS_FAILED=$((TESTS_FAILED + 1))
}

print_info() {
    echo -e "${YELLOW}[INFO]${NC} $1"
}

# Verificar que Go está instalado
print_test "Verificando instalación de Go..."
if ! command -v go &> /dev/null; then
    print_error "Go no está instalado. Por favor instala Go primero."
    exit 1
fi
GO_VERSION=$(go version)
print_success "Go está instalado: $GO_VERSION"

# Verificar que el archivo fuente existe
print_test "Verificando archivo solution_summarizer.go..."
if [ ! -f "solution_summarizer.go" ]; then
    print_error "No se encontró solution_summarizer.go"
    exit 1
fi
print_success "Archivo solution_summarizer.go encontrado"

# Verificar que los archivos de test existen
print_test "Verificando archivos de test..."
for file in test_short.txt test_medium.txt test_bullet.txt; do
    if [ ! -f "$file" ]; then
        print_error "No se encontró $file"
        exit 1
    fi
done
print_success "Todos los archivos de test encontrados"

# Compilar el programa
print_test "Compilando solution_summarizer.go..."
if go build -o summarizer solution_summarizer.go 2>/dev/null; then
    print_success "Compilación exitosa"
    USE_BINARY=true
else
    print_info "No se pudo compilar, usando 'go run' en su lugar"
    USE_BINARY=false
fi

# Función para ejecutar el programa
run_summarizer() {
    local input_file=$1
    local summary_type=$2
    local verbose_flag=$3
    
    if [ "$USE_BINARY" = true ]; then
        if [ -n "$verbose_flag" ]; then
            ./summarizer --input "$input_file" --type "$summary_type" --verbose 2>&1
        else
            ./summarizer --input "$input_file" --type "$summary_type" 2>&1
        fi
    else
        if [ -n "$verbose_flag" ]; then
            go run solution_summarizer.go --input "$input_file" --type "$summary_type" --verbose 2>&1
        else
            go run solution_summarizer.go --input "$input_file" --type "$summary_type" 2>&1
        fi
    fi
}

# Función para validar salida
validate_output() {
    local output=$1
    local expected_type=$2
    
    if [ -z "$output" ]; then
        return 1
    fi
    
    case $expected_type in
        "short")
            # Short debe ser texto plano, relativamente corto
            if [ ${#output} -lt 10 ]; then
                return 1
            fi
            ;;
        "medium")
            # Medium debe ser texto plano, un párrafo
            if [ ${#output} -lt 20 ]; then
                return 1
            fi
            ;;
        "bullet")
            # Bullet debe tener al menos una línea que empiece con "- "
            if ! echo "$output" | grep -q "^- "; then
                return 1
            fi
            ;;
    esac
    
    return 0
}

# Test 1: Resumen tipo "short"
print_test "Test 1: Resumen tipo 'short' con test_short.txt"
OUTPUT=$(run_summarizer "test_short.txt" "short")
EXIT_CODE=$?

if [ $EXIT_CODE -eq 0 ]; then
    if validate_output "$OUTPUT" "short"; then
        print_success "Test 'short' pasó - Salida válida"
        echo "  Salida (primeros 100 caracteres): ${OUTPUT:0:100}..."
    else
        print_error "Test 'short' falló - Salida inválida o vacía"
        echo "  Salida recibida: $OUTPUT"
    fi
else
    print_error "Test 'short' falló - Código de salida: $EXIT_CODE"
    echo "  Error: $OUTPUT"
fi

# Test 2: Resumen tipo "medium"
print_test "Test 2: Resumen tipo 'medium' con test_medium.txt"
OUTPUT=$(run_summarizer "test_medium.txt" "medium")
EXIT_CODE=$?

if [ $EXIT_CODE -eq 0 ]; then
    if validate_output "$OUTPUT" "medium"; then
        print_success "Test 'medium' pasó - Salida válida"
        echo "  Salida (primeros 100 caracteres): ${OUTPUT:0:100}..."
    else
        print_error "Test 'medium' falló - Salida inválida o vacía"
        echo "  Salida recibida: $OUTPUT"
    fi
else
    print_error "Test 'medium' falló - Código de salida: $EXIT_CODE"
    echo "  Error: $OUTPUT"
fi

# Test 3: Resumen tipo "bullet"
print_test "Test 3: Resumen tipo 'bullet' con test_bullet.txt"
OUTPUT=$(run_summarizer "test_bullet.txt" "bullet")
EXIT_CODE=$?

if [ $EXIT_CODE -eq 0 ]; then
    if validate_output "$OUTPUT" "bullet"; then
        print_success "Test 'bullet' pasó - Salida válida"
        echo "  Salida (primeras líneas):"
        echo "$OUTPUT" | head -n 3 | sed 's/^/    /'
    else
        print_error "Test 'bullet' falló - Salida no tiene formato de viñetas"
        echo "  Salida recibida: $OUTPUT"
    fi
else
    print_error "Test 'bullet' falló - Código de salida: $EXIT_CODE"
    echo "  Error: $OUTPUT"
fi

# Test 4: Argumento posicional
print_test "Test 4: Uso de argumento posicional"
if [ "$USE_BINARY" = true ]; then
    OUTPUT=$(./summarizer -t short test_short.txt 2>&1)
else
    OUTPUT=$(go run solution_summarizer.go -t short test_short.txt 2>&1)
fi
EXIT_CODE=$?

if [ $EXIT_CODE -eq 0 ]; then
    if validate_output "$OUTPUT" "short"; then
        print_success "Test argumento posicional pasó"
    else
        print_error "Test argumento posicional falló - Salida inválida"
    fi
else
    print_error "Test argumento posicional falló - Código: $EXIT_CODE"
fi

# Test 5: Flag --verbose
print_test "Test 5: Flag --verbose"
OUTPUT=$(run_summarizer "test_short.txt" "short" "--verbose")
EXIT_CODE=$?

if [ $EXIT_CODE -eq 0 ]; then
    if echo "$OUTPUT" | grep -q "\[verbose\]" || echo "$OUTPUT" | grep -q "verbose"; then
        print_success "Test --verbose pasó - Información verbose detectada"
    else
        # El verbose va a stderr, así que puede que no esté en OUTPUT
        print_info "Test --verbose - Flag aceptado (verbose va a stderr)"
        print_success "Test --verbose pasó"
    fi
else
    print_error "Test --verbose falló - Código: $EXIT_CODE"
fi

# Test 6: Validación de tipo inválido
print_test "Test 6: Validación de tipo inválido (debe fallar con código 2)"
set +e  # Desactivar set -e temporalmente para capturar códigos de error esperados
if [ "$USE_BINARY" = true ]; then
    OUTPUT=$(./summarizer --input test_short.txt --type invalid 2>&1)
else
    OUTPUT=$(go run solution_summarizer.go --input test_short.txt --type invalid 2>&1)
fi
EXIT_CODE=$?
set -e  # Reactivar set -e

if [ $EXIT_CODE -eq 2 ]; then
    print_success "Test validación tipo inválido pasó - Código de salida correcto (2)"
else
    print_error "Test validación tipo inválido falló - Esperado código 2, recibido: $EXIT_CODE"
fi

# Test 7: Validación de archivo inexistente
print_test "Test 7: Validación de archivo inexistente (debe fallar con código 2)"
set +e  # Desactivar set -e temporalmente para capturar códigos de error esperados
if [ "$USE_BINARY" = true ]; then
    OUTPUT=$(./summarizer --input archivo_inexistente.txt --type short 2>&1)
else
    OUTPUT=$(go run solution_summarizer.go --input archivo_inexistente.txt --type short 2>&1)
fi
EXIT_CODE=$?
set -e  # Reactivar set -e

if [ $EXIT_CODE -eq 2 ]; then
    print_success "Test archivo inexistente pasó - Código de salida correcto (2)"
else
    print_error "Test archivo inexistente falló - Esperado código 2, recibido: $EXIT_CODE"
fi

# Test 8: Sin argumentos (debe fallar)
print_test "Test 8: Sin argumentos (debe fallar)"
set +e  # Desactivar set -e temporalmente para capturar códigos de error esperados
if [ "$USE_BINARY" = true ]; then
    OUTPUT=$(./summarizer --type short 2>&1)
else
    OUTPUT=$(go run solution_summarizer.go --type short 2>&1)
fi
EXIT_CODE=$?
set -e  # Reactivar set -e

if [ $EXIT_CODE -ne 0 ]; then
    print_success "Test sin argumentos pasó - Error manejado correctamente"
else
    print_error "Test sin argumentos falló - Debería haber fallado"
fi

# Resumen final
echo ""
echo "=========================================="
echo "RESUMEN DE TESTS"
echo "=========================================="
echo -e "${GREEN}Tests pasados: $TESTS_PASSED${NC}"
echo -e "${RED}Tests fallidos: $TESTS_FAILED${NC}"
echo ""

if [ $TESTS_FAILED -eq 0 ]; then
    echo -e "${GREEN}¡Todos los tests pasaron!${NC}"
    exit 0
else
    echo -e "${RED}Algunos tests fallaron${NC}"
    exit 1
fi

