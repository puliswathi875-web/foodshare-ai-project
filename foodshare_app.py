import streamlit as st
import pandas as pd
from sklearn.linear_model import LinearRegression
from geopy.distance import geodesic

# -------------------------
# PAGE CONFIG
# -------------------------
st.set_page_config(page_title="FoodShare AI", page_icon="🍱")

st.title("🍱 FoodShare – Prevent Food Waste App")
st.write("AI system that predicts surplus food and connects restaurants with NGOs.")

# -------------------------
# USER DATABASE
# -------------------------
users = {
    "restaurant1": {"password": "1234", "role": "restaurant"},
    "restaurant2": {"password": "abcd", "role": "restaurant"},
    "ngo1": {"password": "ngo123", "role": "ngo"},
    "ngo2": {"password": "ngo456", "role": "ngo"}
}

# -------------------------
# SESSION STATES
# -------------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "role" not in st.session_state:
    st.session_state.role = None

if "donations" not in st.session_state:
    st.session_state.donations = []

# -------------------------
# LOGIN SYSTEM
# -------------------------
st.sidebar.title("Login")

username = st.sidebar.text_input("Username")
password = st.sidebar.text_input("Password", type="password")

if st.sidebar.button("Login"):

    if username in users and users[username]["password"] == password:

        st.session_state.logged_in = True
        st.session_state.role = users[username]["role"]
        st.success("Login Successful!")

    else:

        st.error("Invalid Login")

if not st.session_state.logged_in:
    st.warning("Please login first.")
    st.stop()

# -------------------------
# AI TRAINING DATASET
# -------------------------
data = {
    "customers":[80,90,70,150,200,120,110],
    "food_prepared":[100,110,90,180,230,150,140],
    "food_sold":[80,95,65,160,210,130,120],
    "leftover":[20,15,25,20,20,20,20]
}

df = pd.DataFrame(data)

X = df[["customers","food_prepared","food_sold"]]
y = df["leftover"]

model = LinearRegression()
model.fit(X,y)

# -------------------------
# NGO DATABASE
# -------------------------
ngo_data = {
    "NGO Name":["Helping Hands","Food Bank Trust","Care Society","Hope Foundation"],
    "City":["Hyderabad","Secunderabad","Warangal","Karimnagar"],
    "Latitude":[17.3850,17.4399,17.9689,18.4386],
    "Longitude":[78.4867,78.4983,79.5941,79.1288]
}

ngo_df = pd.DataFrame(ngo_data)

# =====================================================
# RESTAURANT DASHBOARD
# =====================================================
if st.session_state.role == "restaurant":

    st.header("🍴 Restaurant Dashboard")

    customers = st.number_input("Number of Customers",value=100)
    food_prepared = st.number_input("Meals Prepared",value=120)
    food_sold = st.number_input("Meals Sold",value=90)

    st.subheader("Restaurant Location")

    res_lat = st.number_input("Latitude",value=17.3850)
    res_lon = st.number_input("Longitude",value=78.4867)

    if st.button("Predict Food Waste"):

        input_data = [[customers,food_prepared,food_sold]]

        prediction = model.predict(input_data)

        leftover = int(prediction[0])

        st.subheader("AI Prediction Result")
        st.write("Predicted Leftover Meals:",leftover)

        if leftover > 0:

            st.success(f"{leftover} meals available for donation")

            restaurant_location = (res_lat,res_lon)

            distances=[]

            for index,row in ngo_df.iterrows():

                ngo_location=(row["Latitude"],row["Longitude"])

                dist=geodesic(restaurant_location,ngo_location).km

                distances.append(dist)

            ngo_df["Distance_km"]=distances

            nearby_ngos=ngo_df.sort_values("Distance_km").head(3)

            st.subheader("Nearest NGOs")

            st.dataframe(nearby_ngos[["NGO Name","City","Distance_km"]])

            map_df=nearby_ngos.rename(columns={"Latitude":"lat","Longitude":"lon"})

            st.map(map_df[["lat","lon"]])

            if st.button("Donate Food"):

                donation = {
                    "Restaurant":username,
                    "Meals":leftover,
                    "Status":"Pending"
                }

                st.session_state.donations.append(donation)

                st.success("Food donation added successfully!")

        else:

            st.warning("No food waste predicted today.")

# =====================================================
# NGO DASHBOARD
# =====================================================
if st.session_state.role == "ngo":

    st.header("🤝 NGO Dashboard")

    if len(st.session_state.donations)==0:

        st.info("No food donations available yet.")

    else:

        donation_df = pd.DataFrame(st.session_state.donations)

        st.subheader("Available Donations")

        st.dataframe(donation_df)

        for i in range(len(donation_df)):

            if st.button(f"Request Pickup {i}"):

                st.session_state.donations[i]["Status"]="Pickup Requested"

                st.success("Pickup request sent!")

# -------------------------
# LIVE TRACKING
# -------------------------
st.subheader("📊 Live Donation Tracking")

if len(st.session_state.donations)>0:

    tracking_df=pd.DataFrame(st.session_state.donations)

    st.dataframe(tracking_df)

# -------------------------
# TRAINING DATA DISPLAY
# -------------------------
st.subheader("AI Training Dataset")

st.dataframe(df)
