# Infocepts Data & AI - Document-Grounded Chat Application

An enterprise-grade Streamlit-based chat application that connects to Langflow to provide intelligent, document-grounded responses from policy PDFs, branded for Infocepts Data & AI.

## Features

- **Conversational AI**: ChatGPT-like conversational experience with full context awareness
- **Langflow Integration**: Connects to Langflow backend for document processing and LLM orchestration
- **Suggested Questions**: Context-aware FAQ suggestions
- **Reference Formatting**: Clean, structured references with direct PDF viewing
- **Professional Branding**: Infocepts Data & AI logo watermark and enterprise-grade UI

## Setup

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment**
   - Copy `.env.example` to `.env`
   - Set your Langflow API URL and Flow ID:
     ```
     LANGFLOW_API_URL=http://localhost:7860/api/v1
     LANGFLOW_FLOW_ID=your_flow_id_here
     ```

3. **Setup Langflow Backend**
   - Ensure Langflow is running and accessible
   - Create a flow in Langflow that handles:
     - Document ingestion and processing
     - Vector search/retrieval
     - LLM response generation
     - Reference extraction
   - Get your Flow ID from Langflow

4. **Add Logo (Optional)**
   - Place your Infocepts logo as `assets/logo.png` for watermark

5. **Run the Application**
   ```bash
   streamlit run app.py
   ```

## Project Structure

```
.
├── app.py                 # Main Streamlit application (single file)
├── assets/                # Logo and branding assets (optional)
├── .env                   # Environment variables (create from .env.example)
└── requirements.txt      # Python dependencies
```

## Langflow Integration

The application expects your Langflow flow to:
- Accept input as `input_value` (string)
- Return output with structure:
  ```json
  {
    "outputs": [{
      "outputs": [{
        "results": {
          "message": {
            "content": "Response text"
          }
        }
      }]
    }],
    "references": [
      {
        "source": "document.pdf",
        "page": 1,
        "section": "Section Title",
        "purpose": "Purpose description",
        "filepath": "path/to/document.pdf"
      }
    ]
  }
  ```

Adjust the `call_langflow_api()` function in `app.py` to match your specific Langflow flow's input/output schema.

## Usage

1. Ensure Langflow backend is running with your document processing flow
2. Start the Streamlit application
3. Ask questions about the policies
4. View references at the bottom of responses
5. Click suggested questions for quick queries

## Configuration

- Modify `app.py` to adjust UI settings and Langflow API integration
- Update `.env` for Langflow connection settings
- Customize branding by updating CSS in `setup_css()` function

