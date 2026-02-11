import dash
from dash import Input, Output, State, html
import dash_bootstrap_components as dbc
from utils import format_search_results


def register_callbacks(app, index):
    """Register all callbacks for the app"""

    @app.callback(
        [
            Output("suggestions-store", "data"),
            Output("suggestions-container", "style"),
            Output("suggestions-container", "children"),
        ],
        [Input("search-input", "value")],
        [State("country-dropdown", "value")],
        prevent_initial_call=True,
    )
    def fetch_suggestions(search_query, country_filter):
        """Fetch address suggestions as user types"""

        # Hide suggestions if input is too short
        if not search_query or len(search_query.strip()) < 4:
            return [], {"display": "none"}, []

        if index is None:
            return [], {"display": "none"}, []

        try:
            # Build search query with country filter
            modified_query = search_query
            if country_filter:
                modified_query = f"{search_query} {country_filter}"

            # Query the vector search index
            results = index.similarity_search(
                query_text=modified_query,
                columns=[
                    "id",
                    "address1",
                    "city",
                    "state",
                    "country",
                    "postal_code",
                    "zip4",
                ],
                num_results=5,
                query_type="FULL_TEXT",
            )

            # Check if results exist
            if (
                not results
                or "result" not in results
                or "data_array" not in results["result"]
            ):
                return [], {"display": "none"}, []

            # Extract results
            data_array = results["result"]["data_array"]
            scores = results["result"].get("scores", None)

            if not data_array:
                return [], {"display": "none"}, []

            # Format results for storage
            formatted_results = format_search_results(data_array, scores)

            # Create suggestion buttons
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
                            ]
                        ),
                    ],
                    id={"type": "suggestion-item", "index": i},
                    action=True,
                    className="suggestion-item",
                )
                for i, result in enumerate(formatted_results)
            ]

            suggestions_list = dbc.ListGroup(
                suggestion_items,
                className="position-absolute w-100 mt-1 shadow-lg",
                style={"zIndex": 1000, "maxHeight": "400px", "overflowY": "auto"},
            )

            return (
                formatted_results,
                {"display": "block", "position": "relative"},
                suggestions_list,
            )

        except Exception as e:
            print(f"Error fetching suggestions: {e}")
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
    def select_address(n_clicks, suggestions):
        """Handle address selection from suggestions"""

        # Check if any suggestion was clicked
        if not any(n_clicks):
            return dash.no_update, dash.no_update

        # Find which suggestion was clicked
        clicked_index = next((i for i, clicks in enumerate(n_clicks) if clicks), None)

        if clicked_index is None or not suggestions:
            return dash.no_update, dash.no_update

        selected = suggestions[clicked_index]

        # Create selected address display
        selected_display = dbc.Card(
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
                    ]
                ),
            ],
            className="mt-3 border-0 shadow-sm",
        )

        # Hide suggestions after selection
        return selected_display, {"display": "none"}
