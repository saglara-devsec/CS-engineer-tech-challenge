# Python 3.11+
"""
Best TV Series in Genre - Implementation

This module implements the bestInGenre function that queries an external API
to find the TV series with the highest IMDb rating within a given genre.

"""

import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from functools import reduce
from typing import Any

try:
    import requests
    from requests.exceptions import (
        RequestException,
        Timeout,
        ConnectionError as RequestsConnectionError,
    )
except ImportError:
    raise ImportError(
        "requests library is required. Install it with: pip install requests"
    )

# ============================================================================
# Configuration Constants
# ============================================================================

# Static URL allowlist - prevents SSRF attacks
ALLOWED_BASE_URL = "https://jsonmock.hackerrank.com/api/tvseries"

# Input validation constraints
MAX_GENRE_LENGTH = 100
GENRE_WHITELIST_PATTERN = re.compile(r"^[a-zA-Z0-9\s\-]+$")

# Network settings
CONNECTION_TIMEOUT = 10  # seconds
READ_TIMEOUT = 30  # seconds
MAX_RESPONSE_SIZE = 10 * 1024 * 1024  # 10 MB

# Resource limits
MAX_PAGES_TO_PROCESS = 1000
MAX_SERIES_PER_PAGE = 10000  # Reasonable upper bound

# Concurrency settings (for V3)
MAX_CONCURRENT_REQUESTS = 10  # Number of parallel API requests

# ============================================================================
# Input Validation Functions
# ============================================================================


def validate_genre(genre: str) -> None:
    """
    Validate genre input according to security requirements.
    
    Validates:
    - Type is string
    - Not empty
    - Max length (100 chars)
    - Whitelist pattern (alphanumeric, spaces, hyphens only)
    
    Args:
        genre: The genre string to validate
        
    Raises:
        TypeError: If genre is not a string
        ValueError: If genre fails validation rules
        
    Security:
        - Fail-fast validation prevents processing invalid input
        - Whitelist pattern prevents injection attacks
        - Length limit prevents resource exhaustion
    """
    if not isinstance(genre, str):
        raise TypeError("genre must be a string")

    if not genre:
        raise ValueError("genre cannot be empty")

    if len(genre) > MAX_GENRE_LENGTH:
        raise ValueError(
            f"genre length ({len(genre)}) exceeds maximum allowed ({MAX_GENRE_LENGTH})"
        )

    if not GENRE_WHITELIST_PATTERN.match(genre):
        raise ValueError(
            "genre must contain only alphanumeric characters, spaces, and hyphens"
        )


# ============================================================================
# Network Security Functions
# ============================================================================


def fetch_page(page_number: int) -> dict[str, Any]:
    """
    Fetch a single page from the API with security controls.
    
    Security measures:
    - Static URL (no user input in URL construction)
    - Explicit timeouts (connection and read)
    - Response size validation
    - HTTP status validation
    - SSL verification (default in requests)
    - Error handling without exposing internal details
    
    Args:
        page_number: The page number to fetch (1-indexed)
        
    Returns:
        Parsed JSON response as dictionary
        
    Raises:
        ValueError: If response is invalid or exceeds size limits
        RuntimeError: For network errors (generic message, no sensitive info)
    """
    # Construct URL with page parameter (page_number is validated as int)
    url = f"{ALLOWED_BASE_URL}?page={page_number}"

    try:
        # Make request with explicit timeouts and SSL verification
        response = requests.get(
            url,
            timeout=(CONNECTION_TIMEOUT, READ_TIMEOUT),
            verify=True,  # SSL certificate verification
        )

        # Validate HTTP status
        if not response.ok:
            raise RuntimeError(
                f"API request failed with status {response.status_code}"
            )

        # Validate response size to prevent memory exhaustion
        content_length = len(response.content)
        if content_length > MAX_RESPONSE_SIZE:
            raise ValueError(
                f"Response size ({content_length} bytes) exceeds maximum "
                f"allowed ({MAX_RESPONSE_SIZE} bytes)"
            )

        # Parse JSON (may raise ValueError for invalid JSON)
        try:
            return response.json()
        except ValueError as e:
            raise ValueError(f"Invalid JSON response from API: {str(e)}")

    except Timeout:
        raise RuntimeError("API request timed out")
    except RequestsConnectionError:
        raise RuntimeError("Failed to connect to API")
    except RequestException as e:
        # Generic error message - don't expose internal details
        raise RuntimeError("API request failed")


# ============================================================================
# Data Validation Functions
# ============================================================================


def validate_api_response_structure(data: dict[str, Any]) -> None:
    """
    Validate the structure of API response.
    
    Ensures required fields exist and have correct types.
    Also handles API error responses (e.g., {"error": "Invalid page number"}).
    
    Args:
        data: The parsed JSON response
        
    Raises:
        ValueError: If structure is invalid or API returned an error
    """
    if not isinstance(data, dict):
        raise ValueError("API response must be a JSON object")

    # Check for API error responses first
    if "error" in data:
        error_message = data.get("error", "Unknown error")
        raise ValueError(f"API returned an error: {error_message}")

    # Validate successful response structure
    required_fields = ["page", "per_page", "total", "total_pages", "data"]
    for field in required_fields:
        if field not in data:
            raise ValueError(f"Missing required field in API response: {field}")

    if not isinstance(data["data"], list):
        raise ValueError("API response 'data' field must be an array")

    # Validate page limits
    if not isinstance(data["total_pages"], int) or data["total_pages"] < 0:
        raise ValueError("Invalid total_pages in API response")

    if data["total_pages"] > MAX_PAGES_TO_PROCESS:
        raise ValueError(
            f"API reports too many pages ({data['total_pages']}), "
            f"exceeds limit ({MAX_PAGES_TO_PROCESS})"
        )

    if len(data["data"]) > MAX_SERIES_PER_PAGE:
        raise ValueError(
            f"Page contains too many series ({len(data['data'])}), "
            f"exceeds limit ({MAX_SERIES_PER_PAGE})"
        )


def validate_series_data(series: dict[str, Any]) -> tuple[str, float, str]:
    """
    Validate and extract series data.
    
    Validates required fields and types, handles nulls/missing values.
    
    Args:
        series: A single series object from API
        
    Returns:
        Tuple of (name, imdb_rating, genre) - all validated
        
    Raises:
        ValueError: If data is invalid or missing required fields
    """
    if not isinstance(series, dict):
        raise ValueError("Series data must be a JSON object")

    # Validate and extract name
    name = series.get("name")
    if not name or not isinstance(name, str):
        raise ValueError("Series must have a valid 'name' field (non-empty string)")

    # Validate and extract imdb_rating
    rating = series.get("imdb_rating")
    if rating is None:
        raise ValueError("Series must have an 'imdb_rating' field")

    # Handle both string and numeric ratings
    if isinstance(rating, str):
        try:
            rating = float(rating)
        except ValueError:
            raise ValueError(f"Invalid imdb_rating format: {rating}")
    elif not isinstance(rating, (int, float)):
        raise ValueError(f"imdb_rating must be numeric, got {type(rating).__name__}")

    rating = float(rating)

    # Validate rating range (IMDb ratings are typically 0-10)
    if rating < 0 or rating > 10:
        raise ValueError(f"imdb_rating out of valid range (0-10): {rating}")

    # Validate and extract genre
    genre = series.get("genre")
    if not genre or not isinstance(genre, str):
        raise ValueError("Series must have a valid 'genre' field (non-empty string)")

    return name, rating, genre


# ============================================================================
# Lightweight Validation Functions (for V2 optimization)
# ============================================================================


def validate_api_response_structure_light(data: dict[str, Any]) -> None:
    """
    Lightweight validation of API response structure.
    
    Only validates essential fields needed for processing.
    Used in V2 for pages after the first one.
    
    Args:
        data: The parsed JSON response
        
    Raises:
        ValueError: If essential structure is invalid
    """
    if not isinstance(data, dict):
        raise ValueError("API response must be a JSON object")
    
    # Check for API error responses
    if "error" in data:
        error_message = data.get("error", "Unknown error")
        raise ValueError(f"API returned an error: {error_message}")
    
    # Only validate essential fields
    if "data" not in data:
        raise ValueError("Missing required field in API response: data")
    
    if not isinstance(data["data"], list):
        raise ValueError("API response 'data' field must be an array")


def validate_series_data_light(series: dict[str, Any]) -> tuple[str, float, str] | None:
    """
    Lightweight validation and extraction of series data.
    
    Only validates essential fields needed for comparison.
    Returns None if data is invalid (instead of raising exception).
    Used in V2 for faster processing in the loop.
    
    Args:
        series: A single series object from API
        
    Returns:
        Tuple of (name, imdb_rating, genre) if valid, None otherwise
    """
    if not isinstance(series, dict):
        return None
    
    # Quick existence checks
    name = series.get("name")
    rating = series.get("imdb_rating")
    genre = series.get("genre")
    
    # Essential validations only
    if not name or not isinstance(name, str):
        return None
    
    if rating is None:
        return None
    
    # Quick rating conversion
    try:
        rating = float(rating)
        if rating < 0 or rating > 10:
            return None
    except (ValueError, TypeError):
        return None
    
    if not genre or not isinstance(genre, str):
        return None
    
    return name, rating, genre


# ============================================================================
# Core Business Logic
# ============================================================================


def compare_series(
    current_best: tuple[str, float] | None, candidate: tuple[str, float]
) -> tuple[str, float]:
    """
    Compare two series and return the better one.
    
    Comparison rules:
    1. Higher rating wins
    2. On tie, alphabetically smaller name wins
    
    Args:
        current_best: Current best series (name, rating) or None
        candidate: Candidate series (name, rating)
        
    Returns:
        The better series (name, rating)
    """
    if current_best is None:
        return candidate

    _, current_rating = current_best
    candidate_name, candidate_rating = candidate

    # Higher rating wins
    if candidate_rating > current_rating:
        return candidate
    elif candidate_rating < current_rating:
        return current_best
    else:
        # Tie: alphabetically smaller name wins
        if candidate_name < current_best[0]:
            return candidate
        else:
            return current_best


# ============================================================================
# Main Function
# ============================================================================


def bestInGenreV1(genre: str) -> str:
    """
    V1: Encuentra la serie con mayor calificación IMDb dentro del género dado.
    
    Versión con validaciones completas y uso de tuplas/comprehensions.
    
    Args:
        genre: El género a buscar (case-insensitive)
               Debe contener solo caracteres alfanuméricos, espacios y guiones
               Máximo 100 caracteres
        
    Returns:
        El nombre de la serie con mayor calificación IMDb en el género dado.
        En caso de empate de rating, retorna el nombre alfabéticamente menor.
        
    Raises:
        TypeError: Si genre no es un string
        ValueError: Si genre no cumple con las reglas de validación
        RuntimeError: Si hay errores de red o la API no responde correctamente
        ValueError: Si el género no se encuentra en ninguna serie
    """
    validate_genre(genre)
    normalized_genre = genre.strip().lower()

    try:
        first_page_data = fetch_page(1)
        validate_api_response_structure(first_page_data)
    except (ValueError, RuntimeError) as e:
        raise RuntimeError(f"Failed to fetch initial data from API: {str(e)}")

    total_pages = first_page_data["total_pages"]

    if total_pages > MAX_PAGES_TO_PROCESS:
        raise ValueError(
            f"Cannot process {total_pages} pages. Maximum allowed: {MAX_PAGES_TO_PROCESS}"
        )

    def get_matching_series_from_page(page_data: dict[str, Any]) -> list[tuple[str, float]]:
        """Extrae series que coinciden con el género de una página."""
        matching = []
        for series_item in page_data["data"]:
            try:
                name, rating, series_genre = validate_series_data(series_item)
                series_genres = [g.strip().lower() for g in series_genre.split(",")]
                if normalized_genre in series_genres:
                    matching.append((name, rating))
            except ValueError:
                continue
        return matching

    # Procesar primera página
    all_matching_series = get_matching_series_from_page(first_page_data)

    # Procesar páginas restantes usando generador
    for page_num in range(2, total_pages + 1):
        try:
            page_data = fetch_page(page_num)
            validate_api_response_structure(page_data)
            all_matching_series.extend(get_matching_series_from_page(page_data))
        except (ValueError, RuntimeError):
            continue

    if not all_matching_series:
        raise ValueError(f"No series found for genre: {genre}")

    best_series = reduce(compare_series, all_matching_series, None)
    return best_series[0]


def bestInGenreV2(genre: str) -> str:
    """
    V2: Encuentra la serie con mayor calificación IMDb dentro del género dado.
    
    Versión optimizada con concurrencia y validaciones ligeras.
    
    Optimizaciones:
    - Requests en paralelo usando ThreadPoolExecutor
    - Validación completa solo en primera página
    - Validaciones ligeras en páginas subsecuentes
    - Validación ligera de datos de series (solo campos esenciales)
    
    Args:
        genre: El género a buscar (case-insensitive)
               Debe contener solo caracteres alfanuméricos, espacios y guiones
               Máximo 100 caracteres
        
    Returns:
        El nombre de la serie con mayor calificación IMDb en el género dado.
        En caso de empate de rating, retorna el nombre alfabéticamente menor.
        
    Raises:
        TypeError: Si genre no es un string
        ValueError: Si genre no cumple con las reglas de validación
        RuntimeError: Si hay errores de red o la API no responde correctamente
        ValueError: Si el género no se encuentra en ninguna serie
    """
    validate_genre(genre)
    normalized_genre = genre.strip().lower()

    try:
        first_page_data = fetch_page(1)
        validate_api_response_structure(first_page_data)
    except (ValueError, RuntimeError) as e:
        raise RuntimeError(f"Failed to fetch initial data from API: {str(e)}")

    total_pages = first_page_data["total_pages"]

    if total_pages > MAX_PAGES_TO_PROCESS:
        raise ValueError(
            f"Cannot process {total_pages} pages. Maximum allowed: {MAX_PAGES_TO_PROCESS}"
        )

    best_series: tuple[str, float] | None = None

    # Procesar primera página
    for series_item in first_page_data["data"]:
        series_data = validate_series_data_light(series_item)
        if series_data is None:
            continue
        
        name, rating, series_genre = series_data
        series_genres = [g.strip().lower() for g in series_genre.split(",")]
        
        if normalized_genre in series_genres:
            best_series = compare_series(best_series, (name, rating))

    # Procesar páginas restantes en paralelo
    if total_pages > 1:
        page_numbers = list(range(2, total_pages + 1))
        
        def fetch_and_process_page(page_num: int) -> list[tuple[str, float]]:
            """Procesa una página y retorna las series que coinciden."""
            matching_series = []
            try:
                page_data = fetch_page(page_num)
                validate_api_response_structure_light(page_data)
                
                for series_item in page_data["data"]:
                    series_data = validate_series_data_light(series_item)
                    if series_data is None:
                        continue
                    
                    name, rating, series_genre = series_data
                    series_genres = [g.strip().lower() for g in series_genre.split(",")]
                    
                    if normalized_genre in series_genres:
                        matching_series.append((name, rating))
            except (ValueError, RuntimeError):
                pass
            return matching_series

        with ThreadPoolExecutor(max_workers=MAX_CONCURRENT_REQUESTS) as executor:
            future_to_page = {
                executor.submit(fetch_and_process_page, page_num): page_num
                for page_num in page_numbers
            }
            
            for future in as_completed(future_to_page):
                try:
                    matching_series = future.result()
                    for name, rating in matching_series:
                        best_series = compare_series(best_series, (name, rating))
                except Exception:
                    pass

    if best_series is None:
        raise ValueError(f"No series found for genre: {genre}")

    return best_series[0]

# ============================================================================
# Main Execution Block (for testing/CLI usage)
# ============================================================================

if __name__ == "__main__":
    """
    Ejecución directa del script.
    
    Ejecuta V1 y V2 y compara tiempos de ejecución.
    
    Ejemplos de uso:
        python solution_best_in_genre.py
        python solution_best_in_genre.py Action
        python solution_best_in_genre.py "Sci-Fi"
    """
    import sys

    if len(sys.argv) > 1:
        genre = sys.argv[1]
    else:
        genre = "Action"

    print("=" * 70)
    print(f"Buscando la mejor serie del género: {genre}")
    print("=" * 70)
    print()

    print("📊 Ejecutando V1 (Validaciones Completas + Fetch Secuencial)...")
    try:
        start_time_v1 = time.time()
        result_v1 = bestInGenreV1(genre)
        end_time_v1 = time.time()
        time_v1 = end_time_v1 - start_time_v1
        
        print(f"✅ V1 Resultado: {result_v1}")
        print(f"⏱️  V1 Tiempo: {time_v1:.4f} segundos")
        v1_success = True
    except ValueError as e:
        print(f"❌ V1 Error de validación: {e}", file=sys.stderr)
        v1_success = False
        time_v1 = None
    except RuntimeError as e:
        print(f"❌ V1 Error de red/API: {e}", file=sys.stderr)
        v1_success = False
        time_v1 = None
    except Exception as e:
        print(f"❌ V1 Error inesperado: {e}", file=sys.stderr)
        v1_success = False
        time_v1 = None

    print()

    print("📊 Ejecutando V2 (Concurrencia + Validaciones Ligeras)...")
    try:
        start_time_v2 = time.time()
        result_v2 = bestInGenreV2(genre)
        end_time_v2 = time.time()
        time_v2 = end_time_v2 - start_time_v2
        
        print(f"✅ V2 Resultado: {result_v2}")
        print(f"⏱️  V2 Tiempo: {time_v2:.4f} segundos")
        v2_success = True
    except ValueError as e:
        print(f"❌ V2 Error de validación: {e}", file=sys.stderr)
        v2_success = False
        time_v2 = None
    except RuntimeError as e:
        print(f"❌ V2 Error de red/API: {e}", file=sys.stderr)
        v2_success = False
        time_v2 = None
    except Exception as e:
        print(f"❌ V2 Error inesperado: {e}", file=sys.stderr)
        v2_success = False
        time_v2 = None

    print()
    print("=" * 70)
    print("📈 COMPARACIÓN DE RESULTADOS")
    print("=" * 70)

    if v1_success and v2_success:
        if result_v1 == result_v2:
            print(f"✅ Ambas versiones coinciden: {result_v1}")
        else:
            print(f"⚠️  Resultados diferentes:")
            print(f"   V1: {result_v1}")
            print(f"   V2: {result_v2}")
    
    if time_v1 is not None and time_v2 is not None:
        print()
        print("⏱️  COMPARACIÓN DE TIEMPOS:")
        print(f"   V1 (Validaciones Completas + Fetch Secuencial): {time_v1:.4f} segundos")
        print(f"   V2 (Concurrencia + Validaciones Ligeras): {time_v2:.4f} segundos")
        
        if time_v2 < time_v1:
            improvement = ((time_v1 - time_v2) / time_v1) * 100
            print(f"   🚀 V2 es {improvement:.2f}% más rápido que V1")
            print(f"   ⚡ Mejora: {time_v1 - time_v2:.4f} segundos")
        elif time_v1 < time_v2:
            slowdown = ((time_v2 - time_v1) / time_v1) * 100
            print(f"   ⚠️  V2 es {slowdown:.2f}% más lento que V1")
            print(f"   📉 Diferencia: {time_v2 - time_v1:.4f} segundos")
        else:
            print(f"   ⚖️  Ambas tienen el mismo tiempo")
    
    print()
    print("🔒 COMPARACIÓN DE SEGURIDAD Y OPTIMIZACIONES:")
    print("   V1: Validación completa en cada página y cada serie")
    print("      - Máxima seguridad y robustez")
    print("      - Detecta todos los problemas de datos")
    print("      - Uso de tuplas/comprehensions")
    print("      - Requests secuenciales")
    print()
    print("   V2: Concurrencia + Validaciones Ligeras")
    print("      - Validación completa solo en primera página")
    print("      - Validación ligera en páginas subsecuentes")
    print("      - Requests en paralelo (hasta 10 simultáneos)")
    print("      - Máxima velocidad manteniendo seguridad")
    
    print()
    print("=" * 70)
    
    if not v1_success or not v2_success:
        sys.exit(1)

