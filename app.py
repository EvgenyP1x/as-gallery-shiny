from shiny import App, ui, render
import numpy as np
import matplotlib.pyplot as plt

# UI
app_ui = ui.page_fluid(

    # Centered title
    ui.div(
        ui.h2("Histogram of Data"),
        style="text-align: center;"
    ),

    # Centered slider + label
    ui.div(
        ui.div(
            ui.input_slider("bins", "Number of bins", min=5, max=50, value=20),
            style="text-align: center;"
        ),
        style="display: flex; justify-content: center;"
    ),

    # Taller plot
    ui.div(
        ui.output_plot("hist", height="700px"),
        style="margin-top: 20px;"
    )
)

# Server
def server(input, output, session):

    @output
    @render.plot
    def hist():
        data = np.random.normal(loc=0, scale=1, size=1000)

        fig, ax = plt.subplots()

        # Light grey background
        fig.patch.set_facecolor("#f2f2f2")
        ax.set_facecolor("#f2f2f2")

        # Histogram
        n, bins, patches = ax.hist(data, bins=input.bins(), edgecolor="black")

        # Color bins using colormap
        cmap = plt.cm.viridis
        for i, patch in enumerate(patches):
            patch.set_facecolor(cmap(i / len(patches)))

        ax.set_title("Distribution of Data")
        ax.set_xlabel("Value")
        ax.set_ylabel("Frequency")

        return fig

# App
app = App(app_ui, server)

if __name__ == "__main__":
    app.run()