import streamlit as st

# Page configuration
st.set_page_config(
    page_title="LapyPrice",
    page_icon="💻",
    layout="wide"
)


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
    st.image(
        "assets/magnific_laptop-with-white-screen-isolated-white-wall-231208-8594_vQnECkna47.png",
        use_container_width=True
    )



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

with st.form("laptop_details"):

    # BASIC LAPTOP INFORMATION
    st.subheader("Basic Laptop Information")

    col1, col2 = st.columns(2)

    with col1:
        brand = st.selectbox(
            "Brand name",
            ["HP", "Dell", "Apple", "Lenovo",
             "Asus", "Microsoft", "Acer"]
        )

        model = st.selectbox(
            "Laptop model",
            ["MacBook Pro 13", "ZBook 15",
             "Latitude 5420", "ThinkPad T480",
             "Latitude 7490", "ProBook 450",
             "IdeaPad 3", "ThinkPad X1 Carbon",
             "Precision 5540", "ExpertBook",
             "Surface Laptop 3", "Swift 3",
             "ZenBook 14", "TravelMate P2",
             "EliteBook 840", "Inspiron 15",
             "Surface Laptop 4", "VivoBook 15",
             "Pavilion 15", "MacBook Pro 15",
             "MacBook Air", "Aspire 5",
             "Surface Pro 7", "ThinkPad T14"]
        )

    with col2:
        manufacture_year = st.selectbox(
            "Manufacture year",
            list(range(2025, 2015, -1))
        )

        laptop_age = st.number_input(
            "Laptop age (years)",
            min_value=1,
            max_value=10,
            value=1
        )

    # HARDWARE SPECIFICATIONS
    st.subheader("Hardware Specifications")

    col1, col2 = st.columns(2)

    with col1:
        processor = st.selectbox(
            "Processor",
            ["Intel Core i3", "Intel Core i5",
             "Intel Core i7", "Intel Core i9",
             "AMD Ryzen 3", "AMD Ryzen 5",
             "AMD Ryzen 7", "Apple M1", "Apple M2"]
        )

        processor_generation = st.selectbox(
            "Processor generation",
            ["6", "7", "8", "9", "10",
             "11", "12", "13", "14",
             "Apple Silicon"]
        )

        ram = st.selectbox(
            "RAM",
            [4, 8, 12, 16, 24, 32, 64]
        )

        storage_type = st.selectbox(
            "Storage type",
            ["SSD", "HDD"]
        )

        storage_capacity = st.selectbox(
            "Storage capacity (GB)",
            [128, 256, 512, 1024, 2048]
        )

    with col2:
        gpu_type = st.selectbox(
            "GPU type",
            ["Integrated", "Dedicated"]
        )

        gpu_model = st.selectbox(
            "GPU model",
            ["AMD Radeon Graphics", "Apple GPU",
             "Intel UHD", "NVIDIA GeForce MX",
             "NVIDIA GeForce RTX", "Intel Iris Xe",
             "AMD Radeon", "NVIDIA GeForce GTX"]
        )

        screen_size = st.selectbox(
            "Screen size (inches)",
            [11.6, 13.3, 14.0, 15.6, 16.0, 17.3]
        )

    # LAPTOP CONDITION
    st.subheader("Laptop Condition")

    condition = st.selectbox(
        "Physical condition",
        ["Like New", "Very Good", "Good", "Fair"]
    )

    battery_health = st.slider(
        "Battery health (%)",
        0, 100, 80
    )

    # ADDITIONAL INFORMATION
    st.subheader("Additional Information")

    col1, col2 = st.columns(2)

    with col1:
        charger_type = st.selectbox(
            "Charger type",
            ["Original", "Compatible", "No Charger"]
        )

        original_box = st.selectbox(
            "Does it have its original box?",
            ["Yes", "No"]
        )

    with col2:
        warranty = st.selectbox(
            "Remaining warranty",
            ["Not specified", "1 Month",
             "3 Months", "6 Months"]
        )

        location = st.selectbox(
            "Your location",
            ["Lagos", "Ibadan", "Abuja",
             "Benin City", "Port Harcourt", "Other"]
        )

    # SUBMIT BUTTON
    submitted = st.form_submit_button(
        "Estimate my laptop"
    )

    if submitted:
        laptop_data = {
            "brand": brand,
            "model": model,
            "manufacture_year": manufacture_year,
            "laptop_age": laptop_age,
            "processor": processor,
            "processor_generation": processor_generation,
            "ram": ram,
            "storage_type": storage_type,
            "storage_capacity": storage_capacity,
            "gpu_type": gpu_type,
            "gpu_model": gpu_model,
            "screen_size": screen_size,
            "condition": condition,
            "battery_health": battery_health,
            "charger_type": charger_type,
            "original_box": original_box,
            "warranty": warranty,
            "location": location
        }

        st.success("Laptop details submitted successfully!")

        st.write(laptop_data)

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
