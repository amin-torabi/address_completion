from dash import Dash
import dash_bootstrap_components as dbc

import callbacks
from layout import layout

app = Dash(
    __name__,
    external_stylesheets=[
        dbc.themes.BOOTSTRAP,
        "https://cdn.jsdelivr.net/npm/bootstrap-icons@1.10.5/font/bootstrap-icons.css",
    ],
)


app.layout = layout

if __name__ == "__main__":
    app.run(debug=True)
