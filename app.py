import streamlit as st
from db import init_db, get_connection
from auth import signup, login
from recommender import get_similar_books
import pandas as pd
import pyttsx3
import tempfile
import os
import time
import re
from transformers import pipeline
from streamlit_option_menu import option_menu

# Utility function to split text into chunks


def split_text_into_chunks(text, max_chars=800):
    sentences = text.split(". ")
    chunks = []
    current = ""

    for s in sentences:
        if len(current) + len(s) < max_chars:
            current += s + ". "
        else:
            chunks.append(current.strip())
            current = s + ". "

    if current.strip():
        chunks.append(current.strip())

    return chunks


summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

st.set_page_config(page_title="📚 Book Recommender", layout="wide")

st.markdown(
    """
    <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@600&display=swap" rel="stylesheet">
    """,
    unsafe_allow_html=True
)


# Load CSS
with open("styles.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Initialize DB
init_db()

if "user_id" not in st.session_state:
    st.session_state["user_id"] = None

with st.sidebar:
    st.sidebar.markdown(
        """
    <h2 style="font-family: 'Montserrat', sans-serif; 
               font-size: 22px; 
               font-weight: 600; 
               text-align: center; 
               color: white; 
               margin-top: 10px;">
        📚 Book Recommender
    </h2>
    """,
        unsafe_allow_html=True
    )

    choice = option_menu(
        menu_title=None,
        options=["Login", "Signup", "Dashboard",
                 "Read a Book!", "My Library", "Liked Books"],
        icons=["box-arrow-in-right", "person-plus",
               "book", "book-half", "collection-play", "heart"],
        menu_icon="cast",
        default_index=0,
        orientation="vertical",
        styles={
            "container": {"padding": "0!important", "background-color": "rgba(255,255,255,0.02)"},
            "icon": {"color": "white", "font-size": "18px"},
            "nav-link": {"font-size": "16px", "text-align": "left", "margin": "5px 0", "color": "white"},
            "nav-link-selected": {"background-color": "#6a11cb", "color": "white", "font-weight": "bold"}
        }
    )
    if st.session_state["user_id"]:
        # Show logout if logged in
        if st.sidebar.button("🚪 Logout"):
            st.session_state["user_id"] = None
            st.sidebar.success("Logged out successfully!")


# Signup Page
if choice == "Signup":
    st.title("🔑 Create an Account")
    username = st.text_input("Username")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")
    if st.button("Sign Up"):
        if signup(username, email, password):
            st.success("Account created! Please login.")
        else:
            st.error("User already exists.")

# Login Page
elif choice == "Login":
    st.title("🔐 Login")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        user_id = login(username, password)
        if user_id:
            st.session_state["user_id"] = user_id
            st.success("Login successful! Go to Dashboard.")
        else:
            st.error("Invalid credentials")

# Dashboard Page
elif choice == "Dashboard":
    if not st.session_state["user_id"]:
        st.warning("Please login to view your dashboard.")
    else:
        st.title("📖 Book Explorer - A Collection of Your Favourite Books!")
        conn = get_connection()
        books = pd.read_sql("SELECT id, title FROM books LIMIT 500", conn)
        conn.close()

        selected_title = st.selectbox("Select a book:", books["title"])
        selected_book_id = books[books.title == selected_title].iloc[0].id

        st.subheader(f"📖 Selected Book: {selected_title}")

        recs = get_similar_books(selected_book_id, top_n=9)

        st.write("### 🔎 Similar Books")
        cols = st.columns(3)
        for i, book in enumerate(recs):
            with cols[i % 3]:
                image_url = book.get("image_url", "")
                if not image_url or str(image_url).strip() == "":
                    image_url = "https://via.placeholder.com/180x220?text=No+Cover"

                st.markdown(f"""
        <div class="book-card">
            <img src="{book.get('image_url', 'https://via.placeholder.com/150')}" width="150">
            <h4>{book['title']}</h4>
            <p><i>{book['authors']}</i></p>
        </div>
        """, unsafe_allow_html=True)

                if st.button("👍 Like", key=f"like{book['id']}"):
                    conn = get_connection()
                    conn.execute("INSERT OR IGNORE INTO likes (user_id, book_id) VALUES (?, ?)",
                                 (st.session_state["user_id"], book["id"]))

                    conn.commit()
                    conn.close()
                    st.success("Book liked!")

# Text-to-Speech Page
elif choice == "Read a Book!":
    if not st.session_state["user_id"]:
        st.warning("⚠️ Please login to read the book.")
    else:
        st.title("📖 Read a Book (Text-to-Speech)")

        uploaded_file = st.file_uploader(
            "Upload a .txt or .pdf file", type=["txt", "pdf"])
        if uploaded_file:
            file_name = uploaded_file.name
            book_text = ""
            if file_name.endswith(".txt"):
                book_text = uploaded_file.read().decode("utf-8")
            elif file_name.endswith(".pdf"):
                try:
                    from PyPDF2 import PdfReader
                    reader = PdfReader(uploaded_file)
                    extracted = []
                    for page in reader.pages:
                        text = page.extract_text()
                        if text:
                            extracted.append(text)
                    book_text = "\n".join(extracted)
                    if not book_text.strip():
                        st.error(
                            "❌ Could not extract text from this PDF. It may be scanned or protected.")
                        st.stop()
                except Exception as e:
                    st.error(f"Error while reading PDF: {e}")
                    st.stop()

            conn = get_connection()
            row = conn.execute("SELECT id FROM uploaded_books WHERE user_id = ? AND title = ?",
                               (st.session_state["user_id"], file_name)).fetchone()
            if row:
                st.info(
                    "ℹ️ This book is already in your library. No need to add again.")
            else:
                conn.execute("INSERT INTO uploaded_books (user_id, title, content) VALUES (?, ?, ?)",
                             (st.session_state["user_id"], file_name, book_text))
                conn.commit()

            st.success(
                f"✅ '{file_name}' has been saved to your library!")

            st.subheader("📖 Book Preview:")
            st.text_area("Full Text", value=book_text,
                         height=400, disabled=True)


# My Library Page
elif choice == "My Library":
    if not st.session_state["user_id"]:
        st.warning("⚠️ Please login to view your library.")
    else:
        st.title("📚 My Library")

        conn = get_connection()
        books = conn.execute("SELECT id, title, content, audio_path FROM uploaded_books WHERE user_id = ?",
                             (st.session_state["user_id"],)).fetchall()
        conn.close()

        if not books:
            st.info(
                "You haven't uploaded any books yet. Go to *Read a Book* to add one!")
        else:
            # Let user pick a book
            titles = [b[1] for b in books]  # title is column index 1
            selected_title = st.selectbox(
                "Select a book from your library:", titles)

            # Find selected book content
            selected_book = next(b for b in books if b[1] == selected_title)
            book_id, title, content, audio_path = selected_book

            # Preview
            st.subheader(f"📖 {title}")
            st.text_area("Full Text", value=content, height=400, disabled=True)

            # Summarise Book Button
            if st.button("📌 Summarise Book", key=f"summarise_{book_id}"):
                progress_bar = st.progress(0)
                with st.spinner("⏳ Generating summary... this may take a few seconds"):
                    for percent in range(0, 100, 10):
                        time.sleep(0.3)
                        progress_bar.progress(percent + 10)

                    text_to_summarize = content[:3000]
                    summary = summarizer(
                        text_to_summarize,
                        max_length=500,
                        min_length=300,
                        do_sample=False
                    )

                progress_bar.empty()
                st.success("✅ Summary generated!")
                st.subheader("📖 Book Summary")

                st.text_area(
                    "Summary",
                    value=summary[0]['summary_text'],
                    height=200,
                    disabled=True
                )

            # Audiobook
            st.subheader("🎧 Audiobook")
            if audio_path and os.path.exists(audio_path):
                st.success("✅ Audiobook available!")
                st.audio(audio_path, format="audio/mp3")

            else:
                st.warning(
                    "No audiobook generated yet. Click below to create one.")

                if st.button("🔊 Generate Audiobook", key=f"generate_{book_id}"):
                    save_dir = "audiobooks"
                    os.makedirs(save_dir, exist_ok=True)

                    audio_path = os.path.join(save_dir, f"book_{book_id}.mp3")

                    chunks = split_text_into_chunks(content, max_chars=800)
                    progress = st.progress(0)

                    engine = pyttsx3.init()
                    # speech speed (lower = slower)
                    engine.setProperty("rate", 160)
                    engine.setProperty("volume", 1.0)  # volume (0.0 to 1.0)

                    temp_files = []
                    with st.spinner("⏳ Generating audiobook... please wait"):
                        for i, chunk in enumerate(chunks):
                            part_path = os.path.join(
                                save_dir, f"book_{book_id}_part_{i}.mp3")
                            engine.save_to_file(chunk, part_path)
                            engine.runAndWait()

                        temp_files.append(part_path)
                        progress.progress(int((i + 1) / len(chunks) * 100))

                        # Merge audio parts
                        with open(audio_path, 'ab') as final_audio:
                            for part in temp_files:
                                with open(part, 'rb') as pf:
                                    final_audio.write(pf.read())
                                os.remove(part)

                    conn = get_connection()
                    conn.execute(
                        "UPDATE uploaded_books SET audio_path = ? WHERE id = ?",
                        (audio_path, book_id)
                    )
                    conn.commit()
                    conn.close()

                    st.success("✅ Audiobook generated successfully!")
                    st.audio(audio_path, format="audio/mp3")

            # Delete
            if st.button("🗑️ Delete Book", key=f"delete_{book_id}"):
                if audio_path and os.path.exists(audio_path):
                    os.remove(audio_path)

                conn = get_connection()
                conn.execute(
                    "DELETE FROM uploaded_books WHERE id = ?", (book_id,))
                conn.commit()
                conn.close()
                st.success(f"'{title}' has been deleted from your library.")
                st.rerun()

# Liked Books Page
elif choice == "Liked Books":
    if not st.session_state.get("user_id"):
        st.warning("⚠️ Please login to view your liked books.")
    else:
        st.title("💜 Liked Books")

        conn = get_connection()
        # fetch liked books details for current user
        rows = conn.execute(
            """
             SELECT b.id, b.title, b.authors, b.image_url
            FROM likes l
            JOIN books b ON l.book_id = b.id
            WHERE l.user_id = ?
            ORDER BY b.title ASC
            """,
            (st.session_state["user_id"],)
        ).fetchall()
        conn.close()

        if not rows:
            st.info(
                "You haven't liked any books yet. Browse the Dashboard and 👍 some books!")
        else:
            # display in a responsive grid (3 per row)
            cols = st.columns(3)
            for i, row in enumerate(rows):
                book_id, title, authors, image_url = row

                # safe image fallback
                if not image_url or str(image_url).strip() == "":
                    image_url = "https://via.placeholder.com/180x220?text=No+Cover"

                with cols[i % 3]:
                    st.markdown(f"""
                    <div class="book-card">
                        <img src="{image_url}" />
                        <h4>{title}</h4>
                        <p><i>{authors if authors else 'Unknown Author'}</i></p>
                    </div>
                    """, unsafe_allow_html=True)

                    # Unlinke / open actions
                    if st.button("💔 Unlike", key=f"unlike_{book_id}"):
                        conn = get_connection()
                        conn.execute("DELETE FROM likes WHERE user_id = ? AND book_id = ?",
                                     (st.session_state["user_id"], book_id))
                        conn.commit()
                        conn.close()
                        st.success("Removed from your liked books.")
                        st.rerun()
