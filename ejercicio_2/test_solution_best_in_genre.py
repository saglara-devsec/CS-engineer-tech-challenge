"""
Unit tests for the bestInGenre function.

Tests cover:
- Basic functionality with mocked API responses
- Case-insensitive genre matching
- Tie-breaking (alphabetical order when ratings are equal)
- Input validation (type, length, whitelist)
- API error handling
- Edge cases (empty results, invalid data, etc.)
- Multiple pages processing with concurrency
"""

import pytest
from unittest.mock import patch, Mock
from solution_best_in_genre import (
    bestInGenre,
    validate_genre,
    validate_api_response_structure,
    validate_series_data,
    validate_series_data_light,
    compare_series,
)


# ============================================================================
# Test Data Helpers
# ============================================================================


def create_api_response(page: int, total_pages: int, data: list) -> dict:
    """Helper to create a mock API response."""
    return {
        "page": page,
        "per_page": 10,
        "total": len(data) * total_pages,
        "total_pages": total_pages,
        "data": data,
    }


def create_series(name: str, rating: float, genre: str) -> dict:
    """Helper to create a mock series object."""
    return {
        "name": name,
        "imdb_rating": rating,
        "genre": genre,
    }


# ============================================================================
# Test Input Validation
# ============================================================================


class TestInputValidation:
    """Test input validation functions."""

    def test_valid_genre(self):
        """Test that valid genres pass validation."""
        validate_genre("Action")
        validate_genre("Sci-Fi")
        validate_genre("Comedy Drama")
        validate_genre("A" * 100)  # Max length

    def test_empty_genre(self):
        """Test that empty genre raises ValueError."""
        with pytest.raises(ValueError, match="cannot be empty"):
            validate_genre("")

    def test_non_string_genre(self):
        """Test that non-string genre raises TypeError."""
        with pytest.raises(TypeError, match="must be a string"):
            validate_genre(123)
        with pytest.raises(TypeError, match="must be a string"):
            validate_genre(None)
        with pytest.raises(TypeError, match="must be a string"):
            validate_genre(["Action"])

    def test_genre_too_long(self):
        """Test that genre exceeding max length raises ValueError."""
        long_genre = "A" * 101  # Exceeds MAX_GENRE_LENGTH (100)
        with pytest.raises(ValueError, match="exceeds maximum allowed"):
            validate_genre(long_genre)

    def test_genre_invalid_characters(self):
        """Test that genre with invalid characters raises ValueError."""
        invalid_genres = [
            "Action!",  # Exclamation mark
            "Sci-Fi@",  # At symbol
            "Comedy#Drama",  # Hash
            "Action$",  # Dollar sign
            "Action.",  # Period
            "Action/Thriller",  # Slash
        ]
        for genre in invalid_genres:
            with pytest.raises(ValueError, match="only alphanumeric"):
                validate_genre(genre)

    def test_genre_valid_characters(self):
        """Test that valid characters pass validation."""
        valid_genres = [
            "Action",
            "Sci-Fi",
            "Comedy Drama",
            "Action123",
            "Action-Thriller",
            "Action Thriller",
        ]
        for genre in valid_genres:
            validate_genre(genre)  # Should not raise


# ============================================================================
# Test API Response Validation
# ============================================================================


class TestAPIResponseValidation:
    """Test API response structure validation."""

    def test_valid_response_structure(self):
        """Test that valid API response passes validation."""
        response = create_api_response(1, 1, [])
        validate_api_response_structure(response)  # Should not raise

    def test_api_error_response(self):
        """Test that API error responses are detected."""
        error_response = {"error": "Invalid page number"}
        with pytest.raises(ValueError, match="API returned an error"):
            validate_api_response_structure(error_response)

    def test_missing_required_fields(self):
        """Test that missing required fields raise ValueError."""
        incomplete_response = {"page": 1}  # Missing other fields
        with pytest.raises(ValueError, match="Missing required field"):
            validate_api_response_structure(incomplete_response)

    def test_data_not_list(self):
        """Test that data field must be a list."""
        invalid_response = {
            "page": 1,
            "per_page": 10,
            "total": 10,
            "total_pages": 1,
            "data": "not a list",  # Should be a list
        }
        with pytest.raises(ValueError, match="must be an array"):
            validate_api_response_structure(invalid_response)


# ============================================================================
# Test Series Data Validation
# ============================================================================


class TestSeriesDataValidation:
    """Test series data validation."""

    def test_valid_series_data(self):
        """Test that valid series data passes validation."""
        series = create_series("Game of Thrones", 9.3, "Action")
        name, rating, genre = validate_series_data(series)
        assert name == "Game of Thrones"
        assert rating == 9.3
        assert genre == "Action"

    def test_missing_name(self):
        """Test that missing name raises ValueError."""
        series = {"imdb_rating": 9.3, "genre": "Action"}
        with pytest.raises(ValueError, match="valid 'name' field"):
            validate_series_data(series)

    def test_empty_name(self):
        """Test that empty name raises ValueError."""
        series = {"name": "", "imdb_rating": 9.3, "genre": "Action"}
        with pytest.raises(ValueError, match="valid 'name' field"):
            validate_series_data(series)

    def test_missing_rating(self):
        """Test that missing rating raises ValueError."""
        series = {"name": "Game of Thrones", "genre": "Action"}
        with pytest.raises(ValueError, match="'imdb_rating' field"):
            validate_series_data(series)

    def test_invalid_rating_type(self):
        """Test that invalid rating type raises ValueError."""
        series = {"name": "Game of Thrones", "imdb_rating": "not a number", "genre": "Action"}
        with pytest.raises(ValueError, match="Invalid imdb_rating format"):
            validate_series_data(series)

    def test_rating_out_of_range(self):
        """Test that rating out of range raises ValueError."""
        series = {"name": "Game of Thrones", "imdb_rating": 11, "genre": "Action"}
        with pytest.raises(ValueError, match="out of valid range"):
            validate_series_data(series)

    def test_string_rating_conversion(self):
        """Test that string ratings are converted to float."""
        series = {"name": "Game of Thrones", "imdb_rating": "9.3", "genre": "Action"}
        name, rating, genre = validate_series_data(series)
        assert isinstance(rating, float)
        assert rating == 9.3

    def test_missing_genre(self):
        """Test that missing genre raises ValueError."""
        series = {"name": "Game of Thrones", "imdb_rating": 9.3}
        with pytest.raises(ValueError, match="valid 'genre' field"):
            validate_series_data(series)

    def test_validate_series_data_light_valid(self):
        """Test that validate_series_data_light works correctly for valid data."""
        series = create_series("Game of Thrones", 9.3, "Action")
        result = validate_series_data_light(series)
        assert result is not None
        name, rating, genre = result
        assert name == "Game of Thrones"
        assert rating == 9.3
        assert genre == "Action"

    def test_validate_series_data_light_invalid_returns_none(self):
        """Test that validate_series_data_light returns None for invalid data."""
        invalid_series = {"name": "Test"}  # Missing required fields
        result = validate_series_data_light(invalid_series)
        assert result is None


# ============================================================================
# Test Series Comparison
# ============================================================================


class TestSeriesComparison:
    """Test series comparison logic."""

    def test_higher_rating_wins(self):
        """Test that higher rating wins."""
        current = ("Series A", 8.5)
        candidate = ("Series B", 9.0)
        result = compare_series(current, candidate)
        assert result == candidate  # Higher rating wins

    def test_lower_rating_loses(self):
        """Test that lower rating loses."""
        current = ("Series A", 9.0)
        candidate = ("Series B", 8.5)
        result = compare_series(current, candidate)
        assert result == current  # Current (higher) wins

    def test_tie_breaks_alphabetically(self):
        """Test that ties break alphabetically (smaller name wins)."""
        current = ("Zebra Series", 9.0)
        candidate = ("Alpha Series", 9.0)  # Same rating, but alphabetically first
        result = compare_series(current, candidate)
        assert result == candidate  # "Alpha" comes before "Zebra"

    def test_first_series_when_none(self):
        """Test that first series is returned when current is None."""
        candidate = ("Series A", 8.5)
        result = compare_series(None, candidate)
        assert result == candidate


# ============================================================================
# Test Main Function - Basic Functionality
# ============================================================================


class TestBasicFunctionality:
    """Test basic bestInGenre functionality with mocked API."""

    @patch("solution_best_in_genre.fetch_page")
    def test_single_page_single_match(self, mock_fetch):
        """Test finding best series in single page with one match."""
        mock_fetch.return_value = create_api_response(
            page=1,
            total_pages=1,
            data=[
                create_series("Game of Thrones", 9.3, "Action"),
                create_series("Breaking Bad", 9.5, "Drama"),
            ],
        )

        result = bestInGenre("Action")
        assert result == "Game of Thrones"

    @patch("solution_best_in_genre.fetch_page")
    def test_single_page_multiple_matches(self, mock_fetch):
        """Test finding best series when multiple matches exist."""
        mock_fetch.return_value = create_api_response(
            page=1,
            total_pages=1,
            data=[
                create_series("Series A", 8.5, "Action"),
                create_series("Series B", 9.5, "Action"),  # Highest rating
                create_series("Series C", 9.0, "Action"),
            ],
        )

        result = bestInGenre("Action")
        assert result == "Series B"  # Highest rating

    @patch("solution_best_in_genre.fetch_page")
    def test_multiple_pages(self, mock_fetch):
        """Test processing multiple pages."""
        # First page
        page1 = create_api_response(
            page=1,
            total_pages=2,
            data=[
                create_series("Series A", 8.5, "Action"),
            ],
        )
        # Second page
        page2 = create_api_response(
            page=2,
            total_pages=2,
            data=[
                create_series("Series B", 9.5, "Action"),  # Best in page 2
            ],
        )

        mock_fetch.side_effect = [page1, page2]

        result = bestInGenre("Action")
        assert result == "Series B"  # Best across all pages
        assert mock_fetch.call_count == 2

    @patch("solution_best_in_genre.fetch_page")
    def test_tie_breaking_alphabetical(self, mock_fetch):
        """Test that ties are broken alphabetically."""
        mock_fetch.return_value = create_api_response(
            page=1,
            total_pages=1,
            data=[
                create_series("Zebra Series", 9.0, "Action"),
                create_series("Alpha Series", 9.0, "Action"),  # Same rating, alphabetically first
            ],
        )

        result = bestInGenre("Action")
        assert result == "Alpha Series"  # Alphabetically smaller

    @patch("solution_best_in_genre.fetch_page")
    def test_genre_not_found(self, mock_fetch):
        """Test that genre not found raises ValueError."""
        mock_fetch.return_value = create_api_response(
            page=1,
            total_pages=1,
            data=[
                create_series("Series A", 8.5, "Drama"),
                create_series("Series B", 9.0, "Comedy"),
            ],
        )

        with pytest.raises(ValueError, match="No series found for genre"):
            bestInGenre("Action")


# ============================================================================
# Test Case-Insensitive Matching
# ============================================================================


class TestCaseInsensitive:
    """Test case-insensitive genre matching."""

    @patch("solution_best_in_genre.fetch_page")
    def test_uppercase_input(self, mock_fetch):
        """Test that uppercase input matches lowercase genre."""
        mock_fetch.return_value = create_api_response(
            page=1,
            total_pages=1,
            data=[create_series("Game of Thrones", 9.3, "action")],  # lowercase in API
        )

        result = bestInGenre("ACTION")  # uppercase input
        assert result == "Game of Thrones"

    @patch("solution_best_in_genre.fetch_page")
    def test_lowercase_input(self, mock_fetch):
        """Test that lowercase input matches uppercase genre."""
        mock_fetch.return_value = create_api_response(
            page=1,
            total_pages=1,
            data=[create_series("Game of Thrones", 9.3, "ACTION")],  # uppercase in API
        )

        result = bestInGenre("action")  # lowercase input
        assert result == "Game of Thrones"

    @patch("solution_best_in_genre.fetch_page")
    def test_mixed_case_input(self, mock_fetch):
        """Test that mixed case input matches any case genre."""
        mock_fetch.return_value = create_api_response(
            page=1,
            total_pages=1,
            data=[create_series("Game of Thrones", 9.3, "Action")],
        )

        result = bestInGenre("AcTiOn")  # mixed case
        assert result == "Game of Thrones"

    @patch("solution_best_in_genre.fetch_page")
    def test_genre_with_spaces(self, mock_fetch):
        """Test that genre with spaces is handled correctly."""
        mock_fetch.return_value = create_api_response(
            page=1,
            total_pages=1,
            data=[create_series("Game of Thrones", 9.3, "  Action  ")],  # spaces in API
        )

        result = bestInGenre("  Action  ")  # spaces in input
        assert result == "Game of Thrones"


# ============================================================================
# Test Error Handling
# ============================================================================


class TestErrorHandling:
    """Test error handling scenarios."""

    @patch("solution_best_in_genre.fetch_page")
    def test_api_error_response(self, mock_fetch):
        """Test handling of API error responses."""
        mock_fetch.return_value = {"error": "Invalid page number"}

        with pytest.raises(RuntimeError, match="Failed to fetch initial data"):
            bestInGenre("Action")

    @patch("solution_best_in_genre.fetch_page")
    def test_invalid_series_data_skipped(self, mock_fetch):
        """Test that invalid series data is skipped without failing."""
        mock_fetch.return_value = create_api_response(
            page=1,
            total_pages=1,
            data=[
                {"name": "Valid Series", "imdb_rating": 9.0, "genre": "Action"},
                {"name": "Invalid Series"},  # Missing required fields - validate_series_data_light returns None
                {"name": "Another Valid", "imdb_rating": 8.5, "genre": "Action"},
            ],
        )

        result = bestInGenre("Action")
        # Should find valid series, skip invalid one (now using validate_series_data_light)
        assert result == "Valid Series"

    @patch("solution_best_in_genre.fetch_page")
    def test_page_failure_continues(self, mock_fetch):
        """Test that if one page fails, processing continues with other pages."""
        # First page succeeds
        page1 = create_api_response(
            page=1,
            total_pages=2,
            data=[create_series("Series A", 8.5, "Action")],
        )
        # Second page fails (simulate exception)
        page2_error = RuntimeError("Page fetch failed")

        mock_fetch.side_effect = [page1, page2_error]

        result = bestInGenre("Action")
        # Should still return result from first page
        # Note: With concurrency, the error in page 2 is caught and skipped
        assert result == "Series A"

    @patch("solution_best_in_genre.fetch_page")
    def test_concurrent_page_processing(self, mock_fetch):
        """Test that multiple pages are processed concurrently."""
        page1 = create_api_response(
            page=1,
            total_pages=3,
            data=[create_series("Series A", 8.0, "Action")],
        )
        page2 = create_api_response(
            page=2,
            total_pages=3,
            data=[create_series("Series B", 9.5, "Action")],  # Best
        )
        page3 = create_api_response(
            page=3,
            total_pages=3,
            data=[create_series("Series C", 8.5, "Action")],
        )

        # With concurrency, pages 2 and 3 are fetched in parallel
        mock_fetch.side_effect = [page1, page2, page3]

        result = bestInGenre("Action")
        assert result == "Series B"
        # fetch_page should be called 3 times (page 1, then pages 2 and 3 in parallel)
        assert mock_fetch.call_count == 3


# ============================================================================
# Test Edge Cases
# ============================================================================


class TestEdgeCases:
    """Test edge cases and boundary conditions."""

    @patch("solution_best_in_genre.fetch_page")
    def test_empty_data_array(self, mock_fetch):
        """Test handling of empty data array."""
        mock_fetch.return_value = create_api_response(
            page=1,
            total_pages=1,
            data=[],  # Empty
        )

        with pytest.raises(ValueError, match="No series found"):
            bestInGenre("Action")

    @patch("solution_best_in_genre.fetch_page")
    def test_single_series(self, mock_fetch):
        """Test with single series in response."""
        mock_fetch.return_value = create_api_response(
            page=1,
            total_pages=1,
            data=[create_series("Only Series", 9.0, "Action")],
        )

        result = bestInGenre("Action")
        assert result == "Only Series"

    @patch("solution_best_in_genre.fetch_page")
    def test_rating_zero(self, mock_fetch):
        """Test that rating of 0 is handled correctly."""
        mock_fetch.return_value = create_api_response(
            page=1,
            total_pages=1,
            data=[create_series("Low Rated", 0.0, "Action")],
        )

        result = bestInGenre("Action")
        assert result == "Low Rated"

    @patch("solution_best_in_genre.fetch_page")
    def test_rating_max(self, mock_fetch):
        """Test that rating of 10.0 is handled correctly."""
        mock_fetch.return_value = create_api_response(
            page=1,
            total_pages=1,
            data=[create_series("Perfect Series", 10.0, "Action")],
        )

        result = bestInGenre("Action")
        assert result == "Perfect Series"

    @patch("solution_best_in_genre.fetch_page")
    def test_multiple_genres_in_response(self, mock_fetch):
        """Test filtering when multiple genres exist in response."""
        mock_fetch.return_value = create_api_response(
            page=1,
            total_pages=1,
            data=[
                create_series("Action Series", 9.0, "Action"),
                create_series("Comedy Series", 8.5, "Comedy"),
                create_series("Drama Series", 9.5, "Drama"),
                create_series("Another Action", 8.0, "Action"),
            ],
        )

        result = bestInGenre("Action")
        assert result == "Action Series"  # Best Action series (9.0 > 8.0)


# ============================================================================
# Test Real-World Scenarios
# ============================================================================


class TestRealWorldScenarios:
    """Test realistic scenarios with multiple series and pages."""

    @patch("solution_best_in_genre.fetch_page")
    def test_complex_multi_page_scenario(self, mock_fetch):
        """Test complex scenario with multiple pages and series."""
        # Page 1: Has some Action series
        page1 = create_api_response(
            page=1,
            total_pages=3,
            data=[
                create_series("Action Hero 1", 8.0, "Action"),
                create_series("Drama Series", 9.5, "Drama"),  # Not Action
                create_series("Action Hero 2", 8.5, "Action"),
            ],
        )

        # Page 2: Has the best Action series
        page2 = create_api_response(
            page=2,
            total_pages=3,
            data=[
                create_series("Best Action", 9.8, "Action"),  # Best!
                create_series("Comedy Show", 7.0, "Comedy"),
            ],
        )

        # Page 3: Has more Action series but lower ratings
        page3 = create_api_response(
            page=3,
            total_pages=3,
            data=[
                create_series("Action Hero 3", 7.5, "Action"),
            ],
        )

        mock_fetch.side_effect = [page1, page2, page3]

        result = bestInGenre("Action")
        assert result == "Best Action"  # Highest rating across all pages
        assert mock_fetch.call_count == 3

    @patch("solution_best_in_genre.fetch_page")
    def test_tie_across_pages(self, mock_fetch):
        """Test tie-breaking across multiple pages."""
        page1 = create_api_response(
            page=1,
            total_pages=2,
            data=[create_series("Zebra Action", 9.0, "Action")],
        )

        page2 = create_api_response(
            page=2,
            total_pages=2,
            data=[create_series("Alpha Action", 9.0, "Action")],  # Same rating, alphabetically first
        )

        mock_fetch.side_effect = [page1, page2]

        result = bestInGenre("Action")
        assert result == "Alpha Action"  # Alphabetically smaller

