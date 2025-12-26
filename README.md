  # 📚 Intelligent Book Recommendation, Summarization & Audiobook System

  An end-to-end **AI-powered Book Recommendation System** that allows users to discover similar books, generate concise summaries, and listen to audiobooks through a modern **Streamlit web interface**.

  This project integrates **content-based filtering**, **natural language processing (NLP)**, and **offline text-to-speech** to enhance the digital reading experience.

  ---

  ## 🚀 Features

  ### 🔍 Book Recommendation
  - Content-based book recommendations
  - Uses **TF-IDF vectorization** and **Cosine Similarity**
  - Recommends books similar to a selected book
  - Independent of other users’ data (cold-start safe)

  ### 🧠 Book Summarization
  - Abstractive text summarization using **Transformer models**
  - Powered by `facebook/bart-large-cnn`
  - Generates human-like summaries
  - Helps users quickly understand book content

  ### 🎧 Audiobook Generation
  - Converts uploaded books into spoken audio
  - Uses **offline Text-to-Speech (pyttsx3)**
  - No internet or API limits
  - Audio generated once and cached for future playback

  ### 👤 User Management
  - Secure login & signup system
  - Each user has a personal library
  - Uploaded books, summaries, and audiobooks are user-specific

  ### 📂 Supported Formats
  - `.txt` files
  - `.pdf` files (text-based PDFs using PyPDF2)

  ---

  ## 🧠 System Architecture

  User Uploads Book  
  ↓  
  Text Extraction (TXT / PDF)  
  ↓  
  Stored in Database  
  ↓  
  Book Recommendation (TF-IDF + Cosine Similarity)  
  ↓  
  Book Summarization (Transformer Model)  
  ↓  
  Audiobook Generation (Offline TTS)

  ---

  ## 🛠️ Technologies Used

  - **Frontend:** Streamlit  
  - **Backend:** Python  
  - **Database:** SQLite  
  - **Recommendation:** TF-IDF, Cosine Similarity  
  - **NLP:** HuggingFace Transformers  
  - **Summarization:** BART (`facebook/bart-large-cnn`)  
  - **Text Extraction:** PyPDF2  
  - **Text-to-Speech:** pyttsx3 (Offline)  
  - **Security:** bcrypt  
  - **Vectorization:** scikit-learn  

  ---

  ## 📊 Recommendation Technique

  This project uses **Content-Based Filtering**, where:
  - Books are represented using textual features
  - TF-IDF converts text into numerical vectors
  - Cosine similarity finds similar books
  - Recommendations do not depend on user count

  Collaborative filtering was intentionally avoided due to cold-start and sparse user data issues.

  ---

  ## 📁 Project Structure

  Book-Recommendation-System/  
  ├── app.py                    
  ├── db.py                   
  ├── auth.py                  
  ├── recommender.py          
  ├── styles.css             
  ├── books.db                  
  ├── audiobooks/              
  ├── requirements.txt        
  └── README.md                 

  ---

  ## ⚙️ Installation & Setup

  1. Clone the repository  
     git clone https://github.com/mkb7007/book-recommendation-system.git  
     cd book-recommendation-system  

  2. Create a virtual environment  
     python -m venv venv  
     venv\\Scripts\\activate  (Windows)  
     source venv/bin/activate (Linux / macOS)  

  3. Install dependencies  
     pip install -r requirements.txt  

  4. Run the application  
     streamlit run app.py  

  ---

  ## 📝 Usage Guide

  1. Sign up and log in  
  2. Upload a `.txt` or `.pdf` book  
  3. View book content in **My Library**  
  4. Generate:
     - Book Summary
     - Audiobook
  5. Explore recommended books  
  6. Listen to audiobooks anytime  

  ---

  ## ⚠️ Notes & Limitations

  - PDF extraction works only for text-based PDFs
  - Audiobook generation for long books may take time
  - Audiobooks are generated once and cached
  - OCR is not used (scanned PDFs are not supported)

  ---

  ## 🎓 Academic Relevance

  This project demonstrates:
  - Practical NLP usage
  - Recommendation system design
  - Offline AI processing
  - Modular architecture
  - Real-world usability

  Suitable for:
  - Final year projects
  - Internship evaluations
  - AI/ML portfolios

  ---

  ## 🔮 Future Enhancements

  - Hybrid recommendation system (Content + Collaborative)
  - Chapter-wise audiobook generation
  - OCR support for scanned PDFs
  - User rating-based personalization
  - Cloud-based TTS integration

  ---

  ## 👤 Author

  Mebin Baby
    

  ---

  ## 📜 License

  This project is developed for **educational purposes only**.
