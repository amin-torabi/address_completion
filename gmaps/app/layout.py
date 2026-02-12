import dash_bootstrap_components as dbc
from dash import dcc, html

layout = dbc.Container(
    [
        # Main card with header
        dbc.Card(
            [
                dbc.CardHeader(
                    [
                        html.H1(
                            "Address Auto-Complete PoC",
                            className="text-center mb-2 fw-bold",
                            style={
                                "background": "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
                                "WebkitBackgroundClip": "text",
                                "WebkitTextFillColor": "transparent",
                            },
                        ),
                        html.P(
                            [
                                "Enter an address to receive real-time suggestions powered by ",
                                html.Strong("Google Maps"),
                            ],
                            className="text-center text-muted mb-0",
                        ),
                    ],
                    className="bg-white border-0",
                ),
                dbc.CardBody(
                    [
                        # Country dropdown
                        dbc.Label("Country", className="fw-bold mb-2"),
                        dcc.Dropdown(
                            id="country-dropdown",
                            options=[  # type: ignore[arg-type]
                                {"label": "🇺🇸 United States", "value": "us"},
                                {"label": "🇨🇦 Canada", "value": "ca"},
                                {"label": "🇦🇺 Australia", "value": "au"},
                                {"label": "🇳🇿 New Zealand", "value": "nz"},
                                {"label": "🇬🇧 United Kingdom", "value": "uk"},
                                {"label": "🌍 Others", "value": ""},
                            ],
                            value="us",
                            placeholder="Select a country",
                            className="mb-3",
                        ),
                        # Address input
                        dbc.Label("Address", className="fw-bold mb-2"),
                        html.Div(
                            [
                                dbc.Input(
                                    id="address-input",
                                    type="text",
                                    placeholder="Start typing an address...",
                                    className="mb-0",
                                ),
                                html.Div(
                                    id="suggestions-container",
                                    style={"display": "none"},
                                ),
                            ],
                            style={"position": "relative"},
                            className="mb-3",
                        ),
                        # Selected address
                        html.Div(id="selected-address"),
                    ],
                ),
            ],
            className="shadow-lg",
            style={"maxWidth": "700px", "margin": "0 auto"},
        ),
        # Store component
        dcc.Store(id="suggestions-store", data=[]),
    ],
    fluid=True,
    className="min-vh-100 py-5",
    style={
        "background": "linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)",
    },
)
