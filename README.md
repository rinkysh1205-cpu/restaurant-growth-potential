# Restaurant Growth Potential Modeling & Strategic Classification System

## Project overview
A descriptive analytics project using the original SkyCity Auckland Restaurants & Bars CSV dataset. It creates a 0–100 Growth Potential Score, five K-Means clusters and restaurant-level strategic recommendations.

## Folder guide
- `data/original_dataset.csv`: original supplied CSV source.
- `data/processed_dataset.csv`: cleaned and scored dataset.
- `analysis.py`: reproducible feature engineering, scoring and clustering.
- `dashboard/app.py`: Streamlit dashboard.
- `reports/`: research paper and executive summary in DOCX and PDF.
- `outputs/`: charts, scored data, methodology and summaries.
- `video_scripts/`: scripts for the required videos.

## Run locally
1. Install Python 3.10 or later.
2. Open a terminal in this project folder.
3. Install dependencies: `pip install -r requirements.txt`
4. Run the analysis: `python analysis.py`
5. Launch the dashboard: `streamlit run dashboard/app.py`

## Publish to GitHub
Create a new public GitHub repository, for example `restaurant-growth-potential`. Upload the contents of this folder (not the outer ZIP). Commit the files. Copy the repository URL beginning with `https://github.com/`.

## Deploy on Streamlit Community Cloud
Push the project to GitHub. In Streamlit Community Cloud choose **New app**, select the repository, branch, and `dashboard/app.py`, then deploy. Copy the generated `https://...streamlit.app` URL.

## Research paper link
After uploading the PDF to a public location (for example a GitHub repository file or Google Drive with viewer access), copy its HTTPS share URL. Confirm the link opens without sign-in.

## Video links
Record and upload the two videos to a platform that provides shareable HTTPS links. Set access to anyone with the link if permitted by your internship rules.

## Methodology and limitations
- Growth score weights: scale 25%, cost discipline 20%, aggregator independence 15%, profitability 25%, revenue quality 15%.
- Scores are percentile ranks. Five clusters are a project design choice.
- No latitude/longitude exists, so exact geographic mapping is not possible.
- No historical periods exist, so margin consistency over time cannot be calculated.
- Delivery radius is a descriptive proxy only; it does not establish unmet demand.
- KPI weights, rules and clusters should be validated with business stakeholders before real investment decisions.
