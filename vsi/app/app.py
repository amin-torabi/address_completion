import os

import dash
import dash_bootstrap_components as dbc
from callbacks import register_callbacks
from layout import layout
from utils import initialize_vector_search

# Initialize the Dash app with Bootstrap theme and icons
app = dash.Dash(
    __name__,
    external_stylesheets=[
        dbc.themes.BOOTSTRAP,
        dbc.icons.BOOTSTRAP,
    ],
)

# Initialize Vector Search Client
index = initialize_vector_search()

# Set layout
app.layout = layout

# Register callbacks
register_callbacks(app, index)

if __name__ == "__main__":
    # Check if token is set
    if not os.environ.get("DATABRICKS_TOKEN"):
        print("WARNING: DATABRICKS_TOKEN environment variable not set!")

    app.run(debug=True, port=8051)
