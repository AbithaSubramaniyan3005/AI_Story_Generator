
async function generateStory() {
    const events = document.getElementById("events").value;

    const response = await fetch("/generate", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ events: events })
    });

    const data = await response.json();

    if (data.result) {
        document.getElementById("output").innerText = data.result;
    } else {
        document.getElementById("output").innerText = "Error: " + data.error;
    }
}

async function generateAudio() {
    const story = document.getElementById("output").innerText;

    const response = await fetch("/audio", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ story: story })
    });

    const data = await response.json();

    if (data.audio) {
        const audioPlayer = document.getElementById("audioPlayer");
        audioPlayer.src = data.audio;
        audioPlayer.play();
    }
}


function generateStoryVideo() {

    const story = document.getElementById("output").innerText;

    if (!story.trim()) {
        alert("Generate story first!");
        return;
    }

    const sentences = story.split(". ");
    let index = 0;

    const videoContainer = document.getElementById("videoContainer");
    const slide = document.getElementById("slides");
    const bgMusic = document.getElementById("bgMusic"); // 🎵 Music element

    videoContainer.style.display = "flex";


    if (bgMusic) {
        bgMusic.volume = 0.3;     
        bgMusic.currentTime = 0;
        bgMusic.play();
    }

    function showSlide() {

        if (index >= sentences.length) {
            
            if (bgMusic) {
                bgMusic.pause();
                bgMusic.currentTime = 0;
            }
            return;
        }

        
        slide.style.animation = "none";
        slide.offsetHeight; 
        slide.style.animation = null;

        slide.innerText = sentences[index];
        index++;

        setTimeout(showSlide, 3500); 
    }

    showSlide();
}
