from typing import Any

import dash
import dash_bootstrap_components as dbc
from dash import Dash, Input, Output, State, html
from databricks.vector_search.client import (
    VectorSearchIndex,
)

INPUT_MIN_LENGTH = 4
NUM_RESULTS = 20
MIN_SCORE = 0.3  # Lowered from 0.5 to capture more results


def _normalize_postal_code(postal_code: str) -> str:
    """Normalize postal code to match database format.
    
    Canadian format: A1A 1A1 (uppercase with space after 3rd character)
    US format: 12345 or 12345-6789
    """
    postal = postal_code.strip().upper()
    
    # Canadian postal code: A1A1A1 -> A1A 1A1
    # Pattern: letter-digit-letter-digit-letter-digit
    if len(postal) == 6 and postal[0].isalpha() and postal[1].isdigit() and postal[2].isalpha():
        # Insert space after 3rd character if not present
        return f"{postal[:3]} {postal[3:]}"
    
    # Already has space or is US format - return as-is (uppercase)
    return postal


def _build_filters(country_filter: str | None, postal_code: str | None) -> dict[str, str]:
    """Build filters dict for vector search."""
    filters = {}
    if country_filter:
        filters["country"] = country_filter
    if postal_code and postal_code.strip():
        # Normalize postal code to match database format
        normalized_postal = _normalize_postal_code(postal_code)
        filters["postal_code"] = normalized_postal
    return filters


def _create_suggestion_list(
    formatted_results: list[dict[str, Any]],
) -> dbc.ListGroup:
    """Create a list of suggestion items for display."""
    suggestion_items = [
        dbc.ListGroupItem(
            [
                html.Div(
                    [
                        html.Strong(f"{result['Address1']}"),
                        html.Br(),
                        html.Small(
                            f"{result['City']}, {result['State']} {result['Postal Code']}, {result['Country']}",
                            className="text-muted",
                        ),
                    ],
                ),
            ],
            id={"type": "suggestion-item", "index": i},
            action=True,
            className="suggestion-item",
        )
        for i, result in enumerate(formatted_results)
    ]

    return dbc.ListGroup(
        suggestion_items,
        className="position-absolute w-100 mt-1 shadow-lg",
        style={"zIndex": 1000, "maxHeight": "400px", "overflowY": "auto"},
    )


def _create_selected_address_card(selected: dict[str, Any]) -> dbc.Card:
    """Create a card displaying the selected address."""
    return dbc.Card(
        [
            dbc.CardHeader(
                [
                    html.I(className="bi bi-check-circle me-2"),
                    "Selected Address",
                ],
                className="bg-success text-white fw-bold",
            ),
            dbc.CardBody(
                [
                    html.H5(selected["Address1"], className="mb-2"),
                    html.P(
                        f"{selected['City']}, {selected['State']} {selected['Postal Code']}",
                        className="mb-1",
                    ),
                    html.P(
                        f"Country: {selected['Country']}",
                        className="mb-1 text-muted",
                    ),
                    html.P(
                        f"Similarity Score: {selected.get('Similarity', 'N/A')}",
                        className="mb-0 text-muted",
                    ),
                ],
            ),
        ],
        className="mt-3 border-0 shadow-sm",
    )


def register_callbacks(app: Dash, index: VectorSearchIndex | None) -> None:
    """Register all callbacks for the app."""

    @app.callback(
        [
            Output("suggestions-store", "data"),
            Output("suggestions-container", "style"),
            Output("suggestions-container", "children"),
        ],
        [
            Input("search-input", "value"),
            Input("country-dropdown", "value"),
            Input("postal-code-input", "value"),
        ],
        prevent_initial_call=True,
    )
    def fetch_suggestions(
        search_query: str | None,
        country_filter: str | None,
        postal_code: str | None,
    ) -> tuple[list[dict[str, Any]], dict[str, str], list[Any]]:
        """Fetch address suggestions as user types."""
        # Hide suggestions if input is too short
        if not search_query or len(search_query.strip()) < INPUT_MIN_LENGTH:
            return [], {"display": "none"}, []

        if index is None:
            print("ERROR: Vector search index is None")
            return [], {"display": "none"}, []

        try:
            # Build filters dict
            filters = _build_filters(country_filter, postal_code)
            has_postal_filter = "postal_code" in filters

            # Debug logging
            print(f"\n{'='*60}")
            print(f"SEARCH DEBUG INFO:")
            print(f"  Query: '{search_query}'")
            print(f"  Country Filter: '{country_filter}'")
            print(f"  Postal Code: '{postal_code}'")
            print(f"  Built Filters: {filters}")
            print(f"{'='*60}\n")

            # Build search parameters
            search_params = {
                "query_text": search_query.lower().strip(),
                "columns": [
                    "id",
                    "address1",
                    "city",
                    "state",
                    "country",
                    "postal_code",
                    "zip4",
                ],
                "num_results": NUM_RESULTS,
                "query_type": "hybrid",
                "disable_notice": True,
            }

            # Only include filters if we have any
            if filters:
                search_params["filters"] = filters

            print(f"Search params: {search_params}\n")

            # Query the vector search index
            results = index.similarity_search(**search_params)

            print(f"Raw results received: {results is not None}")
            
            # Check if results exist
            if (
                not results
                or "result" not in results
                or "data_array" not in results["result"]
            ):
                print("ERROR: No results or invalid result structure")
                return [], {"display": "none"}, []

            # Extract results
            data_array = results["result"]["data_array"]
            
            print(f"Total rows in data_array: {len(data_array)}")

            if not data_array:
                print("WARNING: data_array is empty")
                return [], {"display": "none"}, []

            # Filter by minimum score and format results
            # Scores are in the last column of each row in hybrid mode
            formatted_results = []
            scores_below_threshold = 0
            
            for row in data_array:
                score = row[-1]  # Last column is the score
                if score > MIN_SCORE:
                    result = {
                        "ID": row[0],
                        "Address1": row[1],
                        "City": row[2],
                        "State": row[3],
                        "Country": row[4],
                        "Postal Code": row[5],
                        "Similarity": f"{score:.4f}",
                    }
                    formatted_results.append(result)
                else:
                    scores_below_threshold += 1

            print(f"Results above MIN_SCORE ({MIN_SCORE}): {len(formatted_results)}")
            print(f"Results below MIN_SCORE: {scores_below_threshold}")
            
            if formatted_results:
                print(f"Top result: {formatted_results[0]['Address1']}, {formatted_results[0]['City']}, Score: {formatted_results[0]['Similarity']}")

            # If no results with postal code filter, retry without it
            if not formatted_results and has_postal_filter:
                print(f"\nNo results with postal code filter, retrying without it...")
                # Remove postal code from filters
                filters_without_postal = {k: v for k, v in filters.items() if k != "postal_code"}
                search_params["filters"] = filters_without_postal if filters_without_postal else {}
                if not filters_without_postal and "filters" in search_params:
                    del search_params["filters"]
                
                print(f"Retry search params: {search_params}\n")
                
                # Retry search
                results = index.similarity_search(**search_params)
                
                if (
                    results
                    and "result" in results
                    and "data_array" in results["result"]
                ):
                    data_array = results["result"]["data_array"]
                    print(f"Retry - Total rows: {len(data_array)}")
                    
                    for row in data_array:
                        score = row[-1]
                        if score > MIN_SCORE:
                            result = {
                                "ID": row[0],
                                "Address1": row[1],
                                "City": row[2],
                                "State": row[3],
                                "Country": row[4],
                                "Postal Code": row[5],
                                "Similarity": f"{score:.4f}",
                            }
                            formatted_results.append(result)
                    
                    print(f"Retry - Results above MIN_SCORE: {len(formatted_results)}")

            if not formatted_results:
                print("WARNING: No results after all attempts\n")
                return [], {"display": "none"}, []

            # Create suggestion buttons
            suggestions_list = _create_suggestion_list(formatted_results)

            print(f"Returning {len(formatted_results)} suggestions\n")
            
            return (
                formatted_results,
                {"display": "block", "position": "relative"},
                suggestions_list,
            )

        except (ValueError, KeyError, ConnectionError, RuntimeError) as e:
            print(f"ERROR fetching suggestions: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            return [], {"display": "none"}, []

    @app.callback(
        [
            Output("selected-address", "children"),
            Output("suggestions-container", "style", allow_duplicate=True),
        ],
        [Input({"type": "suggestion-item", "index": dash.ALL}, "n_clicks")],
        [State("suggestions-store", "data")],
        prevent_initial_call=True,
    )
    def select_address(
        n_clicks: list[int | None],
        suggestions: list[dict[str, Any]] | None,
    ) -> tuple[
        dbc.Card | type[dash._callback.NoUpdate],
        dict[str, str] | type[dash._callback.NoUpdate],
    ]:
        """Handle address selection from suggestions."""
        # Check if any suggestion was clicked
        if not any(n_clicks):
            return dash.no_update, dash.no_update

        # Find which suggestion was clicked
        clicked_index = next((i for i, clicks in enumerate(n_clicks) if clicks), None)

        if clicked_index is None or not suggestions:
            return dash.no_update, dash.no_update

        selected = suggestions[clicked_index]

        # Create selected address display
        selected_display = _create_selected_address_card(selected)

        # Hide suggestions after selection
        return selected_display, {"display": "none"}
