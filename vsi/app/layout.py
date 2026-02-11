from dash import html, dcc
import dash_bootstrap_components as dbc

layout = dbc.Container(
    [
        # Main card with header
        dbc.Card(
            [
                dbc.CardHeader(
                    [
                        html.H1(
                            "Address Vector Search",
                            className="text-center mb-2 fw-bold",
                            style={
                                "background": "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
                                "WebkitBackgroundClip": "text",
                                "WebkitTextFillColor": "transparent",
                            },
                        ),
                        html.P(
                            "Search for addresses using AI-powered vector similarity",
                            className="text-center text-muted mb-0",
                        ),
                    ],
                    className="bg-white border-0",
                ),
                dbc.CardBody(
                    [
                        # Country filter
                        dbc.Label("Country", className="fw-bold mb-2"),
                        dcc.Dropdown(
                            id="country-dropdown",
                            options=[
                                {"label": "🇺🇸 United States", "value": "us"},
                                {"label": "🇨🇦 Canada", "value": "ca"},
                                {"label": "🇦🇺 Australia", "value": "au"},
                                {"label": "🇳🇿 New Zealand", "value": "nz"},
                                {"label": "🇬🇧 United Kingdom", "value": "uk"},
                                {"label": "🌍 All Countries", "value": ""},
                            ],
                            value="",
                            placeholder="Filter by country",
                            className="mb-3",
                        ),
                        # Address input
                        dbc.Label("Address", className="fw-bold mb-2"),
                        html.Div(
                            [
                                dbc.Input(
                                    id="search-input",
                                    type="text",
                                    placeholder="Start typing an address...",
                                    debounce=True,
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
                        # Selected address display
                        html.Div(id="selected-address"),
                        # Loading indicator
                        html.Div(id="loading-output", className="text-center mb-3"),
                    ]
                ),
            ],
            className="shadow-lg",
            style={"maxWidth": "900px", "margin": "0 auto"},
        ),
        # Store component for suggestions
        dcc.Store(id="suggestions-store", data=[]),
    ],
    fluid=True,
    className="min-vh-100 py-5",
    style={
        "background": "linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)",
    },
)
