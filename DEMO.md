# Study Buddy Demo

This demo shows how Study Buddy works with your own trained LLM to explain notes and generate study questions.

## 🎯 What Study Buddy Does

Study Buddy is an AI-powered educational assistant that:
- **Extracts text** from various file formats (PDF, DOCX, images, etc.)
- **Explains content** using your custom-trained LLM in simple terms
- **Generates questions** for active studying and self-assessment
- **Stores everything** locally - no external APIs needed!

## 🚀 Demo Workflow

### Step 1: Upload Your Notes

```
┌─────────────────────────────────────┐
│  📄 Upload Your Study Materials     │
├─────────────────────────────────────┤
│  • PDF textbooks                   │
│  • DOCX lecture notes              │
│  • PNG/JPG of handwritten notes    │
│  • TXT files                       │
│  • Markdown files                  │
└─────────────────────────────────────┘
```

**Example:** Upload a biology textbook chapter about photosynthesis

### Step 2: AI Text Extraction

Study Buddy automatically extracts and processes the text:

```
Original PDF → OCR/Text Extraction → Clean Text
```

**Extracted Text:**
```
"Photosynthesis is the process by which plants convert sunlight, 
carbon dioxide, and water into glucose and oxygen. This process 
occurs in the chloroplasts of plant cells..."
```

### Step 3: Get AI Explanations

Click "Generate Explanation" to get simplified explanations:

```
┌─────────────────────────────────────┐
│  🧠 AI Explanation                  │
├─────────────────────────────────────┤
│  Focus Area: [main concepts      ▼] │
│  ┌─────────────────────────────────┐ │
│  │ [Generate Explanation]          │ │
│  └─────────────────────────────────┘ │
└─────────────────────────────────────┘
```

**AI-Generated Explanation:**
```
"Think of photosynthesis as a plant's kitchen! Plants are like little 
chefs that use three ingredients: sunlight (their energy source), 
carbon dioxide (from the air we breathe out), and water (from their 
roots). They mix these together in special parts of their cells called 
chloroplasts to make sugar for food and oxygen as a bonus gift for us!"
```

### Step 4: Generate Study Questions

Configure and generate personalized study questions:

```
┌─────────────────────────────────────┐
│  ❓ Study Questions                 │
├─────────────────────────────────────┤
│  Questions: [5        ▼]            │
│  Difficulty: [Medium  ▼]            │
│  ┌─────────────────────────────────┐ │
│  │ [Generate Questions]            │ │
│  └─────────────────────────────────┘ │
└─────────────────────────────────────┘
```

**Generated Questions:**

1. **🔤 Multiple Choice (Medium)**
   ```
   Q: What are the three main ingredients plants need for photosynthesis?
   A: Sunlight, carbon dioxide, and water
   ```

2. **✍️ Short Answer (Medium)**
   ```
   Q: Where does photosynthesis occur in plant cells?
   A: Photosynthesis occurs in the chloroplasts of plant cells
   ```

3. **✅ True/False (Easy)**
   ```
   Q: Plants produce oxygen as a byproduct of photosynthesis. True or False?
   A: True - Oxygen is released when plants split water molecules
   ```

### Step 5: Study and Review

All your notes and questions are saved for later review:

```
┌─────────────────────────────────────┐
│  📚 Your Study Library              │
├─────────────────────────────────────┤
│  📄 Biology Chapter 3               │
│      📝 5 questions generated       │
│      🧠 Explanation available       │
│                                     │
│  📄 Physics Notes                   │
│      📝 3 questions generated       │
│                                     │
│  📄 History Timeline                │
│      📝 8 questions generated       │
└─────────────────────────────────────┘
```

## 🎓 Real Example: Physics Notes

Let's see Study Buddy in action with physics content:

### Input Text:
```
"Newton's First Law of Motion states that an object at rest stays at 
rest and an object in motion stays in motion with the same speed and 
in the same direction unless acted upon by an unbalanced force."
```

### AI Explanation:
```
"Newton's first law is about laziness - but for objects! Just like how 
you want to keep lying in bed (staying at rest), objects don't want to 
change what they're doing. A book on your desk will stay there forever 
unless you push it. A rolling ball will keep rolling in a straight line 
forever unless something stops it (like friction or a wall). This 
'laziness' is called inertia!"
```

### Generated Questions:
```
1. 🔤 What is inertia?
   Answer: The tendency of objects to resist changes in their motion

2. ✍️ Give an example of Newton's first law in everyday life.
   Answer: A book staying on a desk until someone pushes it

3. ✅ True/False: A moving object will eventually stop on its own.
   Answer: False - it needs an external force to stop
```

## 🏆 Key Features Demonstrated

### ✅ No External APIs
- Everything runs locally on your machine
- Your data stays private
- No internet required after setup

### ✅ Custom LLM Training
- Train on your specific educational content
- Improve performance over time
- Domain-specific explanations

### ✅ Multi-Format Support
- PDFs, Word docs, images, text files
- OCR for handwritten notes
- Automatic text extraction

### ✅ Intelligent Question Generation
- Multiple question types (MCQ, short answer, T/F)
- Adjustable difficulty levels
- Context-aware questions

### ✅ Beautiful UI
- Modern, intuitive interface
- Drag-and-drop file upload
- Organized note library

## 🚀 Getting Started

Ready to try it yourself?

1. **Quick Setup:**
   ```bash
   ./setup_environment.sh
   ```

2. **Start the Application:**
   ```bash
   ./start_backend.sh    # Terminal 1
   ./start_frontend.sh   # Terminal 2
   ```

3. **Open in Browser:**
   ```
   http://localhost:3000
   ```

4. **Upload Your First Note:**
   - Drag a PDF or text file to the upload area
   - Wait for text extraction
   - Click "View" to see explanations and questions

## 💡 Pro Tips

1. **Better Explanations:**
   - Use the "Focus Area" field (e.g., "formulas", "key concepts")
   - Upload clean, well-structured content
   - Train the model on your specific domain

2. **Quality Questions:**
   - Start with medium difficulty
   - Generate 3-5 questions per topic
   - Review and adjust based on your needs

3. **Effective Study:**
   - Use questions for self-testing
   - Read explanations before diving into details
   - Build a library of processed notes

## 🎯 What Makes This Special

Unlike other AI tools, Study Buddy:
- **Runs entirely offline** - no data leaves your machine
- **Uses YOUR trained model** - customized for your content
- **Learns from your materials** - gets better with more training data
- **Generates unlimited content** - no API limits or costs
- **Respects your privacy** - all processing is local

Start building your personalized AI study assistant today! 🚀 