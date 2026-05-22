export async function getAIReply(message: string) {

  try {

    const response = await fetch(
      "http://192.168.100.4:5000/predict",
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          text: message,
        }),
      }
    );

    const data = await response.json();

    const emotion = data.emotion;

    // CUSTOM REPLIES

    if (emotion === "sadness") {

      return "I'm here for you 💜 Don't worry, things will get better.";
    }

    if (emotion === "joy") {

      return "That's amazing 😄 Keep smiling!";
    }

    if (emotion === "anger") {

      return "Take a deep breath ❤️ Everything will be okay.";
    }

    if (emotion === "fear") {

      return "You are stronger than your fears 🌸";
    }

    if (emotion === "love") {

      return "That's beautiful 💖";
    }

    return `I detected: ${emotion}`;

  } catch (error) {

    console.log(error);

    return "Server not responding";
  }
}