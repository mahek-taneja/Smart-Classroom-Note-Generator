# Smart Classroom Notes

This project is a Streamlit application designed to facilitate the transcription, summarization, and quiz generation of audio notes. It leverages advanced AI models, including Whisper for transcription and GPT for summarization and quiz creation.

## Project Structure

- **main.py**: Entry point of the Streamlit application, initializing the app and defining the user interface components.
- **transcribe.py**: Handles audio preprocessing and transcription using the Whisper model. It includes functions for loading audio, processing it, and generating text transcripts.
- **summarize.py**: Manages the summarization of transcripts and quiz generation using the GPT model. It contains functions for summarizing text and creating quiz questions based on the content.
- **requirements.txt**: Lists all the Python dependencies required for the project.
- **.env**: Contains API keys for Whisper and OpenAI (not pushed to GitHub for security reasons).
- **README.md**: Project description and setup guide.
- **.gitignore**: Specifies files and directories to be ignored by Git.
- **utils/**: Contains helper functions for audio processing and text cleaning.
  - **audio_utils.py**: Functions to convert, chunk, and clean audio files.
  - **text_utils.py**: Functions for text cleaning and prompt templates.
- **data/**: Stores uploaded and processed files.
  - **uploads/**: Original audio uploads.
  - **transcripts/**: Raw transcripts generated from audio files.
  - **outputs/**: Processed outputs, including summaries and quizzes.
- **static/**: Contains static files for the UI.
  - **styles.css**: Custom CSS styles for the Streamlit interface.
- **tests/**: Contains unit tests for the application.
  - **test_transcribe.py**: Unit tests for the transcription functionality.
  - **test_summarize.py**: Unit tests for the summarization and quiz generation functionality.
- **.vscode/**: Contains workspace settings for VS Code.
  - **settings.json**: Configurations for Black, isort, and linting.

## Installation

1. Clone the repository:
   ```
   git clone <repository-url>
   cd smart-classroom-notes
   ```

2. Create a virtual environment and activate it:
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

4. Set up your API keys in the `.env` file.

## Running the Application

To run the Streamlit application, execute the following command:
```
streamlit run main.py
```

Visit `http://localhost:8501` in your web browser to access the application.

## Contributing

Contributions are welcome! Please open an issue or submit a pull request for any enhancements or bug fixes.

## License

This project is licensed under the MIT License. See the LICENSE file for more details.