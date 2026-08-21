/**
 * MoodCanvas Frontend Application
 * ================================
 * Connects to the MoodCanvas API Gateway backend.
 * Replace API_BASE_URL with your deployed API Gateway URL.
 */

// ===== CONFIGURATION =====
// After deploying with SAM, replace this with your API Gateway URL
const API_BASE_URL = "https://YOUR_API_ID.execute-api.us-east-1.amazonaws.com/prod";

// ===== STATE =====
let currentCreation = null;
let todayDate = new Date().toISOString().split("T")[0];

// ===== INITIALIZATION =====
document.addEventListener("DOMContentLoaded", () => {
    loadTodayCreation();
    loadCommunityPrompts();
    loadStyleDNA();
});

// ===== TODAY'S CREATION =====
async function loadTodayCreation() {
    const loading = document.getElementById("loading");
    const card = document.getElementById("creation-card");
    const empty = document.getElementById("empty-state");

    try {
        // Try to load today's creation from API
        const response = await fetch(`${API_BASE_URL}/today`);
        
        if (!response.ok) {
            throw new Error("No creation yet");
        }

        const data = await response.json();
        currentCreation = data.creation || data;

        // Display creation
        displayCreation(currentCreation);
        loading.classList.add("hidden");
        card.classList.remove("hidden");

    } catch (error) {
        console.log("No creation today yet, showing demo:", error.message);
        
        // Show demo creation for presentation purposes
        const demoCreation = getDemoCreation();
        displayCreation(demoCreation);
        currentCreation = demoCreation;
        
        loading.classList.add("hidden");
        card.classList.remove("hidden");
    }
}

function displayCreation(creation) {
    // Title
    document.getElementById("creation-title").textContent = creation.title || "Untitled";

    // Context chips
    const context = creation.context || {};
    const weather = context.weather || {};
    document.getElementById("weather-chip").textContent = `🌤️ ${weather.condition || "Clear"} ${weather.temperature || 25}°C`;
    document.getElementById("mood-chip").textContent = `✨ ${context.day_mood || "Inspired"}`;
    document.getElementById("season-chip").textContent = `🍂 ${context.season || "Summer"}`;

    // Poem
    document.getElementById("creation-poem").textContent = creation.poem || "";

    // Art concept
    document.getElementById("creation-art-concept").textContent = creation.art_concept || "";

    // Art prompt
    document.getElementById("creation-art-prompt").textContent = creation.art_prompt || "";

    // Color palette
    const paletteContainer = document.getElementById("color-palette");
    const colorBar = document.getElementById("color-bar");
    paletteContainer.innerHTML = "";
    colorBar.innerHTML = "";

    const colors = creation.color_palette || ["#6C5CE7", "#A29BFE", "#FD79A8", "#00B894", "#FDCB6E"];
    colors.forEach(color => {
        // Swatches
        const swatch = document.createElement("div");
        swatch.className = "color-swatch";
        swatch.style.backgroundColor = color;
        swatch.dataset.color = color;
        swatch.title = color;
        swatch.onclick = () => copyToClipboard(color);
        paletteContainer.appendChild(swatch);

        // Color bar segments
        const segment = document.createElement("div");
        segment.className = "color-bar-segment";
        segment.style.backgroundColor = color;
        colorBar.appendChild(segment);
    });

    // Mood tags
    const tagsContainer = document.getElementById("mood-tags");
    tagsContainer.innerHTML = "";
    const tags = creation.mood_tags || [];
    tags.forEach(tag => {
        const tagEl = document.createElement("span");
        tagEl.className = "mood-tag";
        tagEl.textContent = `#${tag}`;
        tagsContainer.appendChild(tagEl);
    });

    // Inspiration note
    document.getElementById("creation-inspiration").textContent = 
        creation.inspiration_note || "Inspired by the beauty of today";
}

// ===== FEEDBACK =====
async function submitFeedback(type) {
    const note = document.getElementById("feedback-note");
    
    try {
        const response = await fetch(`${API_BASE_URL}/feedback`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                date: todayDate,
                feedback: type
            })
        });

        if (response.ok) {
            note.textContent = type === "like" 
                ? "💚 Thanks! Your taste is being learned..." 
                : "💜 Noted! The style will adjust...";
            note.style.color = type === "like" ? "#00B894" : "#A29BFE";
        } else {
            throw new Error("API error");
        }
    } catch (error) {
        // Demo mode feedback
        note.textContent = type === "like" 
            ? "💚 Thanks! Your taste is being learned... (demo mode)" 
            : "💜 Noted! The style will adjust... (demo mode)";
        note.style.color = type === "like" ? "#00B894" : "#A29BFE";
    }

    // Disable buttons after feedback
    document.querySelectorAll(".feedback-btn").forEach(btn => {
        btn.disabled = true;
        btn.style.opacity = "0.5";
    });
}

// ===== COMMUNITY PROMPTS =====
async function loadCommunityPrompts() {
    const list = document.getElementById("prompts-list");
    
    try {
        const response = await fetch(`${API_BASE_URL}/prompts`);
        if (!response.ok) throw new Error("API error");
        
        const data = await response.json();
        displayPrompts(data.prompts || []);
    } catch (error) {
        // Show demo prompts
        displayPrompts(getDemoPrompts());
    }
}

function displayPrompts(prompts) {
    const list = document.getElementById("prompts-list");
    list.innerHTML = "";

    prompts.forEach(prompt => {
        const item = document.createElement("div");
        item.className = "prompt-item";
        item.innerHTML = `
            <span class="prompt-text">"${prompt.text || prompt.prompt_text}"</span>
            <span class="prompt-meta">by ${prompt.author || "Anonymous"} · used ${prompt.times_used || 0}x</span>
        `;
        list.appendChild(item);
    });
}

async function submitPrompt() {
    const input = document.getElementById("prompt-input");
    const author = document.getElementById("author-input");
    const text = input.value.trim();
    
    if (!text || text.length < 5) {
        alert("Please enter a prompt (at least 5 characters)");
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/prompts`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                prompt_text: text,
                author: author.value.trim() || "Anonymous"
            })
        });

        if (response.ok) {
            input.value = "";
            author.value = "";
            loadCommunityPrompts();
        }
    } catch (error) {
        // Demo mode — add to list visually
        const list = document.getElementById("prompts-list");
        const item = document.createElement("div");
        item.className = "prompt-item";
        item.innerHTML = `
            <span class="prompt-text">"${text}"</span>
            <span class="prompt-meta">by ${author.value.trim() || "Anonymous"} · just now</span>
        `;
        list.prepend(item);
        input.value = "";
        author.value = "";
    }
}

// ===== STYLE DNA =====
async function loadStyleDNA() {
    // In production, this would fetch from an API endpoint
    // For now, display default/demo style
    const style = getDemoStyle();
    displayStyleDNA(style);
}

function displayStyleDNA(style) {
    document.getElementById("style-tones").textContent = 
        (style.preferred_tones || []).join(", ");
    document.getElementById("style-colors").textContent = 
        (style.color_tendencies || []).join(", ");
    document.getElementById("style-poetry").textContent = 
        style.poetry_style || "";
    document.getElementById("style-art").textContent = 
        style.art_style || "";
    
    // Meters
    document.getElementById("complexity-meter").style.width = 
        `${(style.complexity_level || 0.6) * 100}%`;
    document.getElementById("abstraction-meter").style.width = 
        `${(style.abstraction_level || 0.5) * 100}%`;
    
    // Evolution info
    document.getElementById("style-version").textContent = 
        style.evolution_version || 1;
    document.getElementById("total-likes").textContent = 
        style.feedback_history?.positive || 0;
    document.getElementById("total-dislikes").textContent = 
        style.feedback_history?.negative || 0;
}

// ===== GENERATE NOW =====
async function triggerGeneration() {
    const btn = event.target;
    btn.textContent = "⏳ Generating...";
    btn.disabled = true;

    try {
        const response = await fetch(`${API_BASE_URL}/generate`, {
            method: "POST"
        });

        if (response.ok) {
            const data = await response.json();
            displayCreation(data.creation);
            document.getElementById("empty-state").classList.add("hidden");
            document.getElementById("creation-card").classList.remove("hidden");
        }
    } catch (error) {
        // Demo mode
        const demo = getDemoCreation();
        displayCreation(demo);
        document.getElementById("empty-state").classList.add("hidden");
        document.getElementById("creation-card").classList.remove("hidden");
    }

    btn.textContent = "✨ Generate Now";
    btn.disabled = false;
}

// ===== UTILITIES =====
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        // Could show a toast here
        console.log(`Copied: ${text}`);
    });
}

// ===== DEMO DATA =====
function getDemoCreation() {
    return {
        title: "Whispers of the August Rain",
        poem: `The sky exhales in silver threads,\nweaving stories through humid air—\neach droplet a syllable\nin summer's fading prayer.\n\nBeneath the clouds, colors blur\nlike memories of warmth once held,\nand the earth drinks deeply\nof what the heavens spelled.`,
        art_concept: "A dreamlike scene of rain falling through golden evening light, with translucent droplets catching sunset hues. In the foreground, abstract leaf shapes in deep emerald overlap, while the background dissolves into atmospheric layers of amber and violet. The composition uses soft focus and light bloom effects to create a sense of humid warmth meeting cool rain.",
        art_prompt: "ethereal summer rain at golden hour, translucent droplets, emerald leaves, amber violet atmosphere, impressionistic, soft bloom lighting",
        color_palette: ["#2C3E50", "#F39C12", "#1ABC9C", "#9B59B6", "#E74C3C"],
        mood_tags: ["ethereal", "melancholic", "warm"],
        inspiration_note: "Today's creation draws from the monsoon season meeting a Friday's joyful energy, remixed with the community prompt about 'the texture of silence'.",
        context: {
            weather: { condition: "Rain", temperature: 28 },
            day_mood: "celebration approaching",
            season: "summer"
        }
    };
}

function getDemoPrompts() {
    return [
        { text: "The feeling of finding something you lost long ago", author: "Priya", times_used: 3 },
        { text: "A color that doesn't exist yet", author: "Anonymous", times_used: 5 },
        { text: "What memories smell like", author: "Ravi", times_used: 2 },
        { text: "The space between heartbeats", author: "Meera", times_used: 4 },
        { text: "A letter from your future self", author: "Akarshana", times_used: 1 }
    ];
}

function getDemoStyle() {
    return {
        preferred_tones: ["ethereal", "contemplative", "warm", "hopeful"],
        color_tendencies: ["deep blues", "sunset oranges", "soft greens", "muted golds"],
        poetry_style: "free verse with nature metaphors, emotional depth, and sensory imagery",
        art_style: "impressionistic digital painting with atmospheric lighting and soft color transitions",
        complexity_level: 0.7,
        abstraction_level: 0.55,
        evolution_version: 3,
        feedback_history: { positive: 12, negative: 3 }
    };
}
