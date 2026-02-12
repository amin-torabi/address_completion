from typing import Any

import dash
import dash_bootstrap_components as dbc
from dash import ALL, Input, Output, State, callback, ctx, html
from utils import get_place_details, get_place_suggestions

INPUT_TEXT_MIN_LENGTH = 3


@callback(
    [
        Output("suggestions-container", "children"),
        Output("suggestions-container", "style"),
        Output("suggestions-store", "data"),
    ],
    [
        Input("address-input", "value"),
        Input("country-dropdown", "value"),
    ],
)
def update_suggestions(
    input_value: str | None,
    country_code: str | None,
) -> tuple[list[Any]] | dbc.ListGroup | dict[str, Any] | list[dict[str, Any]]:
    if not input_value or len(input_value) < INPUT_TEXT_MIN_LENGTH:
        return [], {"display": "none"}, []

    suggestions = get_place_suggestions(input_value, country_code)

    if not suggestions:
        return [], {"display": "none"}, []

    # Create clickable suggestion items with pattern-matching IDs
    suggestion_items = []
    for i, suggestion in enumerate(suggestions):
        suggestion_items.append(
            dbc.ListGroupItem(
                suggestion["description"],
                id={"type": "suggestion-item", "index": i},
                n_clicks=0,
                action=True,
                className="border-0 border-bottom",
            ),
        )

    container_style = {
        "position": "absolute",
        "width": "100%",
        "zIndex": "1000",
        "display": "block",
        "maxHeight": "300px",
        "overflowY": "auto",
        "marginTop": "-1px",
    }

    # Wrap in ListGroup for Bootstrap styling
    suggestions_list = dbc.ListGroup(
        suggestion_items,
        className="shadow",
    )

    # Store the suggestions data (including place_ids) in the Store component
    return suggestions_list, container_style, suggestions


@callback(
    [
        Output("selected-address", "children"),
        Output("selected-address", "style"),
        Output("address-input", "value"),
    ],
    [Input({"type": "suggestion-item", "index": ALL}, "n_clicks")],
    [State("suggestions-store", "data")],
    prevent_initial_call=True,
)
def select_address(
    n_clicks_list: list[int],
    suggestions_data: list[dict[str, Any]],
) -> tuple[dbc.Alert | Any, dict[str, str] | Any, str | Any]:
    # Check if any suggestion was clicked
    if not ctx.triggered or not any(n_clicks_list):
        return dash.no_update, dash.no_update, dash.no_update

    # Find which suggestion was clicked
    triggered_id = ctx.triggered[0]["prop_id"]

    # Extract the index from the triggered component
    if "suggestion-item" in triggered_id:
        for i, clicks in enumerate(n_clicks_list):
            if clicks and clicks > 0:
                # Get the selected suggestion from stored data
                selected_suggestion = suggestions_data[i]
                place_id = selected_suggestion["place_id"]

                # Fetch detailed information including postal code and validation
                place_details = get_place_details(place_id)

                if place_details:
                    address = place_details["formatted_address"]
                    postal_code = place_details["postal_code"]
                    validation = place_details["validation_status"]

                    # Determine badge color based on validation status
                    if validation["status"] == "verified":
                        badge_color = "success"
                        alert_color = "success"
                    else:  # partial
                        badge_color = "warning"
                        alert_color = "warning"

                    # Format the display message with validation badge
                    display_text = dbc.Alert(
                        [
                            html.Div(
                                [
                                    dbc.Badge(
                                        f"{validation['icon']} {validation['status'].upper()}",
                                        color=badge_color,
                                        className="me-2",
                                        pill=True,
                                    ),
                                ],
                                className="mb-3",
                            ),
                            html.Div(
                                [
                                    html.Strong("📍 Address", className="d-block mb-2"),
                                    html.Div(address, className="ms-4"),
                                ],
                                className="mb-3",
                            ),
                            (
                                html.Div(
                                    [
                                        html.Strong(
                                            "✉️ Postal Code",
                                            className="d-block mb-2",
                                        ),
                                        html.Div(
                                            (
                                                postal_code
                                                if postal_code
                                                else html.Em("Not available")
                                            ),
                                            className="ms-4",
                                        ),
                                    ],
                                )
                                if postal_code or validation["status"] != "verified"
                                else None
                            ),
                        ],
                        color=alert_color,
                        className="mb-0",
                    )
                else:
                    # Fallback if API call fails
                    display_text = dbc.Alert(
                        f"Selected Address: {selected_suggestion['description']}",
                        color="secondary",
                    )

                # Show the selected address and clear the input
                return (
                    display_text,
                    {"marginTop": "1.5rem"},
                    "",  # Clear the input
                )

    return dash.no_update, dash.no_update, dash.no_update
