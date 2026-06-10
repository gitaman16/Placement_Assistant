document.getElementById('uploadForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const formData = new FormData();
    formData.append('resume', document.getElementById('resume').files[0]);
    formData.append('jd', document.getElementById('jd').value);

    document.getElementById('loader').classList.remove('hidden');
    document.getElementById('results').classList.add('hidden');
    document.getElementById('analyzeBtn').disabled = true;

    try {
        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });
        const data = await response.json();

        document.getElementById('matchScore').innerText = `${data.match_score}%`;

        const populateList = (id, items) => {
            const ul = document.getElementById(id);
            ul.innerHTML = '';
            items.forEach(item => {
                const li = document.createElement('li');
                li.innerText = item;
                ul.appendChild(li);
            });
        };

        populateList('jdSkills', data.analysis.extracted_skills_jd || []);
        populateList('missingSkills', data.analysis.missing_skills || []);
        populateList('techQuestions', data.analysis.tech_questions || []);
        populateList('hrQuestions', data.analysis.hr_questions || []);
        populateList('resumeQuestions', data.analysis.resume_questions || []);

        document.getElementById('suggestions').innerText = data.analysis.improvement_suggestions || "No suggestions available.";

        document.getElementById('results').classList.remove('hidden');

        document.getElementById('chatInput').disabled = false;
        document.getElementById('chatBtn').disabled = false;

    } catch (error) {
        alert("Error analyzing documents.");
    } finally {
        document.getElementById('loader').classList.add('hidden');
        document.getElementById('analyzeBtn').disabled = false;
    }
});

document.getElementById('chatForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const input = document.getElementById('chatInput');
    const query = input.value.trim();
    if (!query) return;

    appendChat(query, 'user');
    input.value = '';

    const chatBtn = document.getElementById('chatBtn');
    chatBtn.disabled = true;

    try {
        const response = await fetch('/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query })
        });
        const data = await response.json();
        appendChat(data.answer, 'bot');
    } catch (error) {
        appendChat('Error connecting to assistant.', 'bot');
    } finally {
        chatBtn.disabled = false;
    }
});

function appendChat(text, sender) {
    const chatHistory = document.getElementById('chatHistory');
    const div = document.createElement('div');
    div.className = `chat-msg ${sender}-msg`;
    div.innerText = text;
    chatHistory.appendChild(div);
    chatHistory.scrollTop = chatHistory.scrollHeight;
}
