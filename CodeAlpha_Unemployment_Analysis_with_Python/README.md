📊 Unemployment Rate Analysis Dashboard

An interactive Streamlit dashboard created from an Exploratory Data Analysis (EDA) notebook on unemployment rates during the 2020 COVID-19 period.

The dashboard converts the original Python/Jupyter Notebook analysis into a user-friendly web interface.

🚀 Features

Upload unemployment CSV dataset directly from the sidebar

Dataset overview and preview

Data cleaning and preprocessing information

Missing-value and duplicate-row checks

Regional unemployment analysis

Average unemployment rate by region

Unemployment trend over time

Region-area filtering

COVID-19 monthly unemployment analysis

Key insights and conclusions

Interactive Streamlit UI

📁 Project Structure

Unemployment-Analysis/
│
├── unemployment_dashboard.py
├── Unemployment_Rate_upto_11_2020.csv
├── requirements.txt
└── README.md

The CSV file is not required to be bundled with the project if you prefer uploading it through the Streamlit sidebar.

🛠️ Technologies Used

Python

Streamlit

Pandas

Matplotlib

Seaborn

📊 Dataset

The dashboard is based on the unemployment dataset:

Unemployment_Rate_upto_11_2020.csv

Important columns include:

Region

Date

Frequency

Estimated Unemployment Rate (%)

Estimated Employed

Estimated Labour Participation Rate (%)

Region.1

longitude

latitude

During preprocessing, the dashboard:

Removes extra spaces from column names.

Converts Date into datetime format.

Extracts Month from Date.

Extracts Year from Date.

Checks missing values.

Checks duplicate rows.

⚙️ Installation

1. Clone the repository

git clone https://github.com/your-username/unemployment-analysis.git
cd unemployment-analysis

2. Create a virtual environment (optional)

python -m venv venv

Windows:

venv\Scripts\activate

Linux/macOS:

source venv/bin/activate

3. Install dependencies

pip install -r requirements.txt

▶️ Run the Dashboard

Run:

streamlit run unemployment_dashboard.py

Streamlit will open the dashboard in your browser.

📂 Dataset Upload

You can either:

Option 1 — Keep CSV in the project folder

Place:

Unemployment_Rate_upto_11_2020.csv

in the same folder as:

unemployment_dashboard.py

The application will automatically detect it.

Option 2 — Upload CSV

Run the application and upload the CSV using the Upload unemployment CSV option in the sidebar.

📈 Dashboard Sections

Dataset Overview

Displays:

First rows

Last rows

Dataset size

Date range

Number of regions

Missing values

Duplicate rows

Column data types

Data Cleaning

Shows the preprocessing performed on the dataset and missing values for each column.

Regional Analysis

Calculates the average unemployment rate for every region and displays a comparison chart.

Trend Analysis

Displays unemployment-rate trends over time and allows filtering by region area.

COVID-19 Impact

Shows the monthly average unemployment rate during the dataset's 2020 period.

Key Insights

Highlights:

COVID-19 unemployment impact

Regional variations

Highest and lowest average unemployment regions

Policy recommendation from the original analysis

💡 Main Insight

The analysis shows noticeable differences in unemployment rates between regions and highlights the unemployment impact during the 2020 COVID-19 period.

👨‍💻 Author

Syed Muhammad Abdullah

Web Developer | Data Science & AI | Machine Learning | Data Analytics with Python

📄 License

This project is created for educational and portfolio purposes.