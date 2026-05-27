from shiny import App, ui, render, reactive
import pandas as pd
from pathlib import Path

# Load painting data
paintings = pd.read_csv(Path(__file__).parent / "www/data/paintings.csv")
# print(paintings)


# ---- UI ----
app_ui = ui.page_fluid(

    # =========================
    # GLOBAL CSS
    # =========================
    ui.tags.style("""

    /* =========================
       SIDEBAR DROPDOWN FIX
    ========================= */
    .sidebar {
        overflow: visible !important;
        position: relative;
        z-index: 10;}
    .selectize-dropdown {
        z-index: 9999 !important;}
    .layout-sidebar {
        overflow: visible !important;}

    /* =========================
       CARD SPACING
    ========================= */
    .card {
        margin-bottom: 20px;}

    /* =========================
       MODAL CENTERING 
    ========================= */
    .modal-dialog {
        margin: 20px auto;
        width: 100%;
        max-width: 1000px;}
    .modal-content {
        max-height: 90vh;
        overflow: hidden;
        border-radius: 12px;}
    .modal-body {
        overflow-y: auto;
        max-height: 75vh;}
    """),

    # TITLE
    ui.h1("AS Gallery", class_="text-center my-4"),

    # TABS
    ui.navset_bar(
        # =========================
        # GALLERY TAB
        # =========================
        ui.nav_panel(
            "Gallery",
            ui.layout_sidebar(
                ui.sidebar(
                    ui.input_selectize(
                        "year_filter",
                        "Year",
                        choices=["All"] + sorted(paintings["year"].astype(str).unique().tolist()),
                        selected="All"),
                    ui.input_selectize(
                        "medium_filter",
                        "Medium",
                        choices=["All"] + sorted(paintings["medium"].unique().tolist()),
                        selected="All")),
                    ui.output_ui("gallery_ui"))),
        # =========================
        # ABOUT TAB
        # =========================
        ui.nav_panel(
            "About",
            ui.div(
                ui.div(
                    ui.img( # Left Image
                        src="artist/artist-without-a-sound.jpg",
                        style="""
                        width:300px;
                        border-radius:10px;
                        flex-shrink:0;
                        """),
                    ui.div( # right Text
                        ui.p(
                            "Are all infinities the same, or are some more infinite than others?",
                            style="font-size:18px; font-weight:500;"),
                        # INSERT PARAGRAPH
                        ui.p(
                            """
                            Locating beauty and art and magic and improvement and keys to excellence and victory in the prolix flux of match play 
                            is not a fractal matter of reducing chaos to pattern. Seemed intuitively to sense that it was a matter not of reduction 
                            at all, but — perversely — of expansion, the aleatory flutter of uncontrolled, metastatic growth — each well-shot ball 
                            admitting of n possible responses, n2 possible responses to those responses, and on into what Incandenza would articulate 
                            to anyone who shared both his backgrounds as a Cantorian continuum of infinities of possible move and response, 
                            Cantorian and beautiful because infoliating, contained, this diagnate infinity of infinities of choice and execution, 
                            mathematically uncontrolled but humanly contained, bounded by the talent and imagination of self and opponent, 
                            bent in on itself by the containing boundaries of skill and imagination that brought one player finally down, 
                            that kept both from winning, that made it, finally, a game, these boundaries of self.
                            """,
                            style="font-size:18px;"),
                        style="margin-left:20px;"),
                    style="""
                    display:flex;
                    align-items:flex-start;
                    padding:30px;
                    """))),
        # =========================
        # CONTACT TAB
        # =========================
        ui.nav_panel(
            "Contacts",
            ui.div(
                ui.h3("Contacts"),
                # ui.p("Email: artist@email.xyz"),
                ui.a(
                    "Send Email",
                    href="mailto:artist@email.xyz",
                    class_="btn btn-primary",
                    style="width:auto; display:inline-block;"),
                ui.hr(),
                # ui.h4("Social Media"),
                ui.p(
                    "Telegram: ",
                    ui.a(
                        "@telegram",
                        href="https://t.me/",
                        target="_blank")),
                ui.p(
                    "Instagram: ",
                    ui.a(
                        "@instagram",
                        href="https://instagram.com/",
                        target="_blank")),
                style="padding:30px;")),
        # =========================
        # TABS' TITLE
        # =========================
        title="AS"))

# ---- SERVER ----
def server(input, output, session):

    @reactive.calc # cached reactive computation: automatically re-run when inputs change, 
                   # cache results when inputs don’t change, share results across multiple outputs
    def filtered_paintings():
        df = paintings.copy()
        if input.year_filter() != "All":
            df = df[df["year"].astype(str) == input.year_filter()]
        if input.medium_filter() != "All":
            df = df[df["medium"] == input.medium_filter()]
        return df

    @output # something that the UI is allowed to display
    @render.ui # return a UI element
    # Function Name must match the placeholder (ui.output_ui("gallery_ui"))
    def gallery_ui():
        df = filtered_paintings()
        cards = []
        for i, row in df.iterrows():  # Loop through each painting
            card = ui.card( # Create a UI "card" container for one painting
                ui.a(ui.img(
                    src=f"paintings/{row['image']}",
                    style="""
                    width:100%;
                    height:auto;
                    object-fit:cover;
                    border-radius:8px;
                    cursor:pointer;
                    """), 
                    href="javascript:void(0)",
                    # Sends the clicked painting index to Shiny server
                    # This triggers reactive event input.selected_painting
                    onclick=f"""
                    Shiny.setInputValue(
                        'selected_painting',
                        {{idx: '{i}', t: Date.now()}},
                        {{priority: 'event'}})
                    """),
                ui.h4(row["title"]), 
                ui.div(
                    ui.p(f"Year: {row['year']}", style="margin:0;"),
                    ui.p(f"Medium: {row['medium']}", style="margin:0;"),
                    ui.p(f"Size: {row['size']}", style="margin:0;"),
                    ui.p(f"Price: {row['price']}", style="margin:0;"),
                    style="line-height:2;"
                ),
                style="margin-bottom:20px;") #  Adds spacing below each card
            cards.append(
                ui.column(4, card)) # Place card in a 3-column grid (12/4 = 3 columns per row)
        return ui.row(*cards) #  # Return all cards arranged in a row layout

    @reactive.effect
    @reactive.event(input.selected_painting)
    def show_modal():
        payload = input.selected_painting()
        idx = int(payload["idx"])
        row = paintings.iloc[idx]
        modal = ui.modal(
            # =========================
            # TITLE
            # =========================
            ui.h2(row["title"]),
            # =========================
            # FLEX CONTENT (IMAGE + TEXT)
            # =========================
            ui.div(
                # LEFT: IMAGE
                ui.img(
                    src=f"paintings/{row['image']}",
                    style="""
                    width:100%;
                    max-width:450px;
                    max-height:70vh;
                    object-fit:contain;
                    border-radius:10px;
                    display:block;
                    """),
                # RIGHT: TEXT
                ui.div(
                    ui.p(f"Year: {row['year']}", style="margin:0;"),
                    ui.p(f"Medium: {row['medium']}", style="margin:0;"),
                    ui.p(f"Size: {row['size']}", style="margin:0;"),
                    ui.p(f"Price: {row['price']}", style="margin:0;"),
                    ui.hr(),
                    ui.p("Please contact the Artist for inquiries."),
                    ui.a(
                        "Email the Artist",
                        href="mailto:artist@email.xyz",
                        class_="btn btn-primary"),
                    style="""
                    flex:1;
                    min-width:250px;
                    """),
                style="""
                display:flex;
                flex-direction:row;
                align-items:flex-start;
                justify-content:center;
                gap:20px;
                flex-wrap:wrap;
                """),
            # =========================
            # MODAL SETTINGS
            # =========================
            easy_close=True,
            size="xl")
        ui.modal_show(modal)


# ---- APP ----
www_dir = Path(__file__).parent / "www"
app = App(app_ui, server, static_assets=www_dir)

if __name__ == "__main__":
    app.run()