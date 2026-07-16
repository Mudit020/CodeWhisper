# 🤖 CodeWhisper - AI-Powered Instant Code Helper

CodeWhisper is a desktop code helper that lets developers get answers without leaving their workflow. Press a hotkey (Ctrl+Shift+Space) to bring up a floating window, get real-time answers from an AI in online mode, or access a local, searchable knowledge base in offline mode.

## ✨ Features

### 🔑 Core Features
- **Floating Overlay UI**: Tkinter-based overlay that stays on top
- **Global Hotkey**: Press `Ctrl+Shift+Space` to toggle the window
- **Dual Mode Operation**:
  - 🌐 **Online Mode**: Uses Google Gemini API for real-time answers
  - 🔒 **Offline Mode**: Local knowledge base with semantic search
- **Smart Fallback**: Automatically switches to offline mode if API fails
- **Cheatsheet Management**: Save, edit, and organize your code snippets
- **Dark/Light Theme**: Toggle between themes
- **Keyword Highlighting**: Highlights search terms in results

### 🎯 Key Capabilities
- **Instant Search**: Get coding answers without leaving your workflow
- **Semantic Search**: Find relevant answers even with different wording
- **Preloaded Knowledge**: Comes with Git, Python, and SQL snippets
- **Threading**: Non-blocking UI during API calls
- **Cross-Platform**: Works on Windows, macOS, and Linux

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Internet connection (for online mode)

### Installation

1. **Clone or download the project**:
   ```bash
   git clone https://github.com/Mudit020/CodeWhisper.git
   cd CodeWhisper
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up Google Gemini API (for online mode)**:
   
   **Option 1: Environment Variable**
   ```bash
   export GEMINI_API_KEY="your_api_key_here"
   ```
   
   **Option 2: Config File**
   Create a `config.json` file:
   ```json
   {
     "gemini_api_key": "your_api_key_here"
   }
   ```
   
   Get your API key from: https://makersuite.google.com/app/apikey

4. **Run the application**:
   ```bash
   python main.py
   ```

## 🎮 Usage

### Basic Usage
1. **Launch**: Run `python main.py`
2. **Toggle Window**: Press `Ctrl+Shift+Space` to show/hide the overlay
3. **Search**: Type your coding question and press Enter or click Search
4. **Save**: Click "💾 Save" to add useful Q&A pairs to your cheatsheet
5. **Manage**: Click "📚" to open the Cheatsheet Manager

### Modes
- **Online Mode (Default)**: Uses Google Gemini API for comprehensive answers
- **Offline Mode**: Searches your local cheatsheet using semantic search
- **Auto-Fallback**: Automatically switches to offline if internet/API fails

### Cheatsheet Manager
- **View All Entries**: Browse your saved questions and answers
- **Add New**: Create new entries manually
- **Edit/Delete**: Modify or remove existing entries
- **Search & Filter**: Find entries by keywords or category
- **Categories**: Organize by Git, Python, SQL, etc.

## 📁 Project Structure

```
CodeWhisper/
├── main.py                 # Main application entry point
├── online_mode.py          # Google Gemini API integration
├── offline_mode.py         # FAISS + sentence-transformers
├── cheatsheet_manager.py   # CRUD operations GUI
├── utils.py               # Helper functions
├── cheatsheet.json        # Local knowledge base
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── config.json           # API configuration (create this)
```

## 🔧 Configuration

### API Configuration
Create a `config.json` file in the project root:
```json
{
  "gemini_api_key": "your_google_gemini_api_key_here"
}
```

### Environment Variables
```bash
export GEMINI_API_KEY="your_api_key_here"
```

## 📦 Packaging

### Create Executable
Package the application into a standalone executable:

```bash
# Install PyInstaller
pip install pyinstaller

# Create executable
pyinstaller --onefile --windowed --name "CodeWhisper" main.py

# The executable will be in the 'dist' folder
```

### Build Options
- `--onefile`: Single executable file
- `--windowed`: No console window (GUI only)
- `--name`: Custom executable name
- `--icon`: Add custom icon (optional)

## 🛠️ Development

### Running in Development Mode
```bash
# Install development dependencies
pip install -r requirements.txt

# Run with debug output
python main.py
```

### Code Structure
- **main.py**: Tkinter UI and application logic
- **online_mode.py**: Google Gemini API integration
- **offline_mode.py**: Local semantic search with FAISS
- **cheatsheet_manager.py**: CRUD operations interface
- **utils.py**: Utility functions and helpers

### Adding New Features
1. **New Search Providers**: Extend `online_mode.py`
2. **UI Improvements**: Modify `main.py` and `cheatsheet_manager.py`
3. **Search Algorithms**: Enhance `offline_mode.py`
4. **Utilities**: Add functions to `utils.py`

## 🔍 Troubleshooting

### Common Issues

**1. Hotkey not working**
- Run as administrator (Windows)
- Check if another application is using the hotkey
- Try restarting the application

**2. API errors**
- Verify your Google Gemini API key
- Check internet connection
- Ensure API quota hasn't been exceeded

**3. FAISS/sentence-transformers issues**
- Install with: `pip install faiss-cpu sentence-transformers`
- For Apple Silicon Macs: `pip install faiss-cpu` (not faiss-gpu)

**4. Application won't start**
- Check Python version (3.8+ required)
- Install all dependencies: `pip install -r requirements.txt`
- Check for missing system libraries

### Performance Tips
- **First Run**: May take time to download ML models
- **Large Cheatsheets**: Consider splitting into categories
- **Memory Usage**: FAISS index is loaded in memory

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

### Development Guidelines
- Follow PEP 8 style guidelines
- Add docstrings to new functions
- Test on multiple platforms
- Update README for new features

## 📄 License

This project is open source. Feel free to use, modify, and distribute.

## 🙏 Acknowledgments

- **Google Gemini API** for online search capabilities
- **Sentence Transformers** for semantic search
- **FAISS** for efficient similarity search
- **Tkinter** for the GUI framework

## 📞 Support

If you encounter issues or have questions:
1. Check the troubleshooting section
2. Search existing issues
3. Create a new issue with details
4. Include your OS, Python version, and error messages

---

**Happy Coding! 🚀**

*Built with ❤️ for developers who want instant coding help without context switching.*
