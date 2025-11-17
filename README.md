### Interactive Supermarket Simulation with Association Rule Mining

#### Author Information

- **Name**: Tuntufye Mwakalasya
- **Student ID**: 6399405
- **Course**: CAI 4002 - Artificial Intelligence
- **Semester**: Fall 2025

#### System Overview

This project is an interactive web application built with Streamlit that demonstrates the process of association rule mining. It allows a user to manually create, import, and preprocess supermarket transactions. It then runs both the Apriori and Eclat algorithms (implemented from scratch) to find purchasing patterns and presents the results in a user-friendly, interactive recommendation format.

#### Technical Stack

- **Language**: Python 3.x
- **Key Libraries**: Streamlit, Pandas
- **UI Framework**: Streamlit

#### Installation

##### Prerequisites
- Python 3.8+
- pip (Python package installer)

#### AI USAGE
"I used a generative AI (Google's Gemini) to assist in building this project. I provided the AI with the project requirements, assignment PDF, and data files. It helped me structure the project by suggesting a clean file organization (separating backend logic in src/ from the Streamlit app.py). It generated the backend Python code for the data preprocessing, Apriori, and Eclat algorithms from scratch. It also wrote the complete Streamlit UI code, which I then debugged with its help to fix import errors and other issues. The AI acted as a pair programmer, generating the core logic which I then tested, integrated, and refined."

#### Performance Results

Tested on provided dataset (89 valid transactions after cleaning):

| Algorithm | Runtime (ms) | Rules Generated |
|-----------|--------------|-----------------|
| Apriori   | 126.53       | 57002           |
| Eclat     | 65.41        | 57002           |

**Parameters**: [min\_support = 0.05, min\_confidence = 0.2 --]

**Analysis**: As shown in the results, **Eclat (65.41 ms)** was significantly faster (approximately 2x) than **Apriori (126.53 ms)**, even when generating a large number of rules. This is the expected outcome, as Eclat's vertical data format and direct TID-set intersections avoid the computationally expensive candidate generation and repeated database scanning steps required by Apriori. The fact that both implementations correctly generated the exact same number of rules (57,002) serves as a strong validation of their correctness.

##### Setup
```bash
# Clone or extract project
clone https://github.com/Tmwakalasya/CAI.git

# Install dependencies from requirements.txt
pip install -r requirements.txt

# Run the Streamlit application
streamlit run app.py


