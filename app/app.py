import sys
from pathlib import Path

import streamlit as st

# Let the app import the backend code from the src folder
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from ebay_predict import MODEL_PATH, load_bundle, predict_price  # noqa: E402

HERO_IMAGE = ROOT / "assets" / "magnific_laptop-with-white-screen-isolated-white-wall-231208-8594_vQnECkna47.png"

# Page configuration
st.set_page_config(
    page_title="LapyPrice",
    page_icon="💻",
    layout="wide"
)


@st.cache_resource
def get_bundle():
    return load_bundle()


def default_index(options, value):
    """Position of the preferred starting choice in a dropdown list."""
    return options.index(value) if value in options else 0


# Desktop Navbar
with st.container(key="desktop_nav"):
    col1, col2 = st.columns([1, 4], vertical_alignment="center")

    with col1:
        st.subheader("LapyPrice")

    with col2:
        nav1, nav2, nav3, nav4 = st.columns(4)

        with nav1:
            st.markdown("[Home](#home)")

        with nav2:
            st.markdown("[How it Works](#how-it-works)")

        with nav3:
            st.markdown("[About](#about)")

        with nav4:
            st.markdown("[Get Estimate](#get-estimate)")


# Mobile Navbar
with st.container(key="mobile_nav"):
    mobile1, mobile2 = st.columns([4, 1])

    with mobile1:
        st.subheader("LapyPrice")

    with mobile2:
        with st.popover("Menu"):
            st.markdown("[Home](#home)")
            st.markdown("[How it Works](#how-it-works)")
            st.markdown("[About](#about)")
            st.markdown("[Get Estimate](#get-estimate)")



# Hero Section

st.markdown("<div id='home'></div>", unsafe_allow_html=True)
st.write(" ")

hero1, hero2 = st.columns([3, 2], vertical_alignment="center")

with hero1:
    st.title("Your laptop has value.")
    st.subheader("Let's find it")

    st.write(
        "Get an estimate of your laptop's resale value based on its specifications, hardware features and condition. Find out what your device could be worth in just a few steps."
    )

    st.markdown(
    '<a href="#get-estimate" class="hero-button">'
    'Estimate my laptop</a>',
    unsafe_allow_html=True
)

with hero2:
    # Only show the picture if the file is there, so the app never crashes without it
    if HERO_IMAGE.exists():
        st.image(str(HERO_IMAGE))



# How It Works Section
st.markdown(
    "<div id='how-it-works'></div>",
    unsafe_allow_html=True
)

st.divider()

st.markdown(
    "<h2 style='text-align: center;'>Three Simple Steps</h2>",
    unsafe_allow_html=True
)

step1, step2, step3 = st.columns(3)

steps = [
    ("01", "Enter Specifications", "Provide your laptop details."),
    ("02", "Analyse Laptop", "Our model analyses the details."),
    ("03", "Get Estimated Price", "Receive your price estimate.")
]

for column, step in zip([step1, step2, step3], steps):
    with column:
        st.html(f"""
        <div style="
            background-color: #FFFFFF;
            border: 1px solid #DCE7FA;
            border-radius: 12px;
            padding: 25px 15px;
            text-align: center;
            min-height: 190px;
        ">
            <div style="
                background-color: #DCE7FA;
                color: #356AE6;
                width: 42px;
                height: 42px;
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                margin: 0 auto 15px;
                font-weight: bold;
            ">{step[0]}</div>

            <h3 style="color: #202B3C; font-size: 18px;">
                {step[1]}
            </h3>

            <p style="color: #667085; font-size: 14px;">
                {step[2]}
            </p>
        </div>
        """ )



# Laptop Estimator Form
st.markdown(
    "<div id='get-estimate'></div>",
    unsafe_allow_html=True
)

st.divider()

st.header("Tell us about your laptop")

# The model file is made by src/train_ebay.py. Stop politely if it is missing.
if not MODEL_PATH.exists():
    st.error(
        "Model file not found. Run `python src/train_ebay.py` first to create "
        "models/ebay_model.joblib."
    )
    st.stop()

bundle = get_bundle()
opts = bundle["options"]
resolution_options = list(opts["resolutions"]) + ["Not sure"]

with st.form("laptop_details"):

    # BASIC LAPTOP INFORMATION
    st.subheader("Basic Laptop Information")

    col1, col2 = st.columns(2)

    with col1:
        brand = st.selectbox(
            "Brand name",
            opts["brands"],
            index=default_index(opts["brands"], "Dell")
        )

    with col2:
        processor = st.selectbox(
            "Processor",
            opts["processors"],
            index=default_index(opts["processors"], "Intel Core i5 11th Gen.")
        )

    # HARDWARE SPECIFICATIONS
    st.subheader("Hardware Specifications")

    col1, col2 = st.columns(2)

    with col1:
        ram = st.selectbox(
            "RAM (GB)",
            opts["ram_gb"],
            index=default_index(opts["ram_gb"], 16)
        )

        storage = st.selectbox(
            "Storage capacity (GB)",
            opts["storage_gb"],
            index=default_index(opts["storage_gb"], 512)
        )

        gpu_type = st.selectbox(
            "Graphics type",
            opts["gpu_types"]
        )

    with col2:
        screen_size = st.selectbox(
            "Screen size (inches)",
            opts["screen_size"],
            index=default_index(opts["screen_size"], 14.0)
        )

        resolution = st.selectbox(
            "Screen resolution",
            resolution_options,
            index=default_index(resolution_options, "1920 x 1080")
        )

    # LAPTOP CONDITION
    st.subheader("Laptop Condition")

    condition = st.selectbox(
        "Condition",
        opts["conditions"],
        index=default_index(opts["conditions"], "Very Good - Refurbished")
    )

    # SUBMIT BUTTON
    submitted = st.form_submit_button(
        "Estimate my laptop"
    )

if submitted:
    result = predict_price(bundle, {
        "brand": brand,
        "processor": processor,
        "ram_gb": ram,
        "storage_gb": storage,
        "screen_size": screen_size,
        "gpu_type": gpu_type,
        "resolution": resolution,
        "condition": condition,
    })

    estimate = 5 * round(result["estimate"] / 5)
    low = 10 * round(result["low"] / 10)
    high = 10 * round(result["high"] / 10)

    st.html(f"""
    <div style="
        background-color: #FFFFFF;
        border: 1px solid #DCE7FA;
        border-radius: 12px;
        padding: 28px 20px;
        text-align: center;
        margin-top: 10px;
    ">
        <div style="color: #667085; font-size: 14px;">Estimated price</div>
        <div style="color: #356AE6; font-size: 48px; font-weight: 700;">
            ${estimate:,.0f}
        </div>
        <div style="color: #202B3C; font-size: 16px; font-weight: 600;">
            Likely range: ${low:,.0f} to ${high:,.0f}
        </div>
    </div>
    """)

    st.caption(
        f"Prices are in US dollars, learned from {bundle['n_rows']:,} eBay listings "
        "(new, open-box and refurbished laptops). The range covers about 80% of "
        f"listings like this one. On test data the model was typically ${bundle['test_mae']:,.0f} "
        "away from the real asking price. This is an estimate, not a guaranteed value."
    )

# Footer Section
st.markdown(
    "<div id='about'></div>",
    unsafe_allow_html=True
)

st.divider()

footer1, footer2, footer3 = st.columns([2, 2, 1])

with footer1:
    st.subheader("LapyPrice")
    st.write(
        "Helping you discover the estimated resale value "
        "of your laptop through machine learning."
    )

with footer2:
    st.subheader("About")
    st.write(
        "LapyPrice is a used laptop price estimation "
        "project that uses laptop specifications and "
        "machine learning to generate price estimates."
    )

with footer3:
    st.subheader("Project Info")
    st.write("Used Laptop Price Estimator")
    st.write("Machine Learning Project")

st.markdown(
    """
    <p style="
        text-align: center;
        color: #667085;
        font-size: 13px;
        margin-top: 30px;
    ">
        © 2026 LapyPrice. All rights reserved.
    </p>
    """,
    unsafe_allow_html=True
)



# Global Styling

st.markdown("""
<style>


/* Import both fonts */
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

/* Default font: Manrope */
html, body, [class*="st-"], button, input, textarea {
    font-family: 'Manrope', sans-serif !important;
}

/* Headings: Plus Jakarta Sans */
h1, h2, h3, h4, h5, h6 {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
}


/* Main hero heading */
h1 {
    font-size: 44px !important;
    font-weight: 700 !important;
    line-height: 1.2 !important;
    color: #202B3C !important;
}


/* Hide mobile navbar on larger screens */
.st-key-mobile_nav {
    display: none;
}

/* Responsive Navbar */
@media screen and (max-width: 768px) {

    .st-key-desktop_nav {
        display: none;
    }

    .st-key-mobile_nav {
        display: block;
    }

}


/* Hide Streamlit's popover expand icons */
div[data-testid="stPopover"] button [data-testid="stIconMaterial"] {
    display: none !important;
}


/* Section headings */
h2 {
    font-size: 30px !important;
    font-weight: 700 !important;
}

/* Smaller headings */
h3 {
    font-size: 21px !important;
    font-weight: 600 !important;
}

/* Paragraphs */
p {
    font-size: 15px !important;
    line-height: 1.7 !important;
}

/* Main page background */
.stApp {
    background-color: #FDFDFD;
}

/* Main content spacing */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* Headings */
h1, h2, h3, h4 {
    color: #202B3C;
}

/* General text */
p, label, .stMarkdown {
    color: #667085;
}


/* Buttons */
.stButton > button {
    background-color: #356AE6;
    color: #FFFFFF !important;
    border: none;
    border-radius: 10px;
    padding: 0.7rem 1.5rem;
    font-weight: 600;
    transition: 0.3s ease;
}

.stButton > button p {
    color: #FFFFFF !important;
}

.stButton > button:hover {
    background-color: #202B3C;
    color: #FFFFFF !important;
    border: none;
}

.hero-button {
    display: inline-block;
    background-color: #356AE6;
    color: #FFFFFF !important;
    padding: 12px 24px;
    border-radius: 10px;
    text-decoration: none !important;
    font-weight: 700;
    transition: 0.3s ease;
}

.hero-button:hover {
    background-color: #202B3C;
    color: #FFFFFF !important;
}


/* Navigation links */
a {
    text-decoration: none;
    color: #667085;
}

/* Navigation links when hovered */
a:hover {
    text-decoration: none;
    color: #356AE6;
}

/* Dividers */
hr {
    border-color: #DCE7FA;
}


/* Main sections */
.stApp {
    background-color: #rgb(244,244,246);
}

/* Soft blue section backgrounds */
section[data-testid="stMain"] {
    background-color: #rgb(244,244,246);
}

/* Give images a little breathing room */
.stImage {
    padding: 10px;
}

/* Subtle divider styling */
hr {
    border: none;
    border-top: 1px solid #DCE7FA;
    margin: 2rem 0;
}


</style>
""", unsafe_allow_html=True)
