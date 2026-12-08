# 🚀 LaunchPilot: Multi-Agent E-Commerce Launch System & Dashboard

LaunchPilot is a decision-support dashboard powered by a collaborative crew of multi-agent specialists. It analyzes competitors, reviews, keywords, pricing margins, and supply chain constraints to construct a reliable, high-yield product launch plan.

This repository hosts the **Streamlit web application**, which allows interactive tuning of unit economics, dynamic safety-stock computations, and direct exploration of our structured product release findings.

---

## 🛠️ Repository Structure

```text
├── app.py                     # Main Streamlit web application
├── requirements.txt           # Standard library dependencies
├── launch_plan.md             # The fully compiled launch strategy report
└── launchpilot_data/          # Core e-commerce market datasets
    ├── competitors.csv
    ├── keywords.csv
    ├── reviews.csv
    └── sales_history.csv
```

---

## ⚡ Quick Start (Local Setup)

To run this Streamlit dashboard locally on your machine:

1. **Clone the repository**:
   ```bash
   git clone <your-repository-url>
   cd <your-repository-directory>
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Streamlit App**:
   ```bash
   streamlit run app.py
   ```

---

## 🌐 Online Streamlit Cloud Deployment

To share your interactive dashboard live:
1. Push this folder structure to a public repository on **GitHub**.
2. Navigate to [Streamlit Community Cloud](https://share.streamlit.io/).
3. Deploy the application by linking it to your GitHub repository and setting the main entry point file to `app.py`.
