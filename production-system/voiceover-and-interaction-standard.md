# Voiceover and Interactive Story Standard

## Audience experience
An animated adventure with original recurring characters. The learner is a member of the team, asked to predict, choose and check answers.

## Neural character voices
The production workflow uses **Mithi v2 Flash**, an open-weight neural TTS model supporting Hindi and English with ten built-in voices. The current character map is:
- Dhruv: Satvik — youthful male voice, curious and energetic.
- Diya: Charvi — youthful female voice, witty and confident.
- Professor Meera: Vaidehi — female voice, slower and reassuring.
- SciBot: Anirban — male voice, playful and brisk.

These are distinct pretrained voice identities, not cloned real people. Delivery descriptions guide the script and scene direction; the model does not guarantee human-level acting or perfect emotion.

## Voice script requirements
Identify speaker, localized line, emotion/intention, pace/emphasis, pronunciation notes, pause timing and subtitle text. Dialogue carries the episode; narrator bridges are brief.

Hindi must be natural spoken Hindi/Hinglish, not word-for-word translation. English must be conversational and age-appropriate. Both editions require fluent language review and science-term checks.

## Audio mix
Dialogue stays intelligible and in front. Duck music under speech and questions. Use purposeful effects for discoveries, failed predictions and answer reveals. Preserve 2–3 seconds of quiet for viewer thinking.

## Viewer participation
A standard MP4 is not a branching interactive app. Use direct-to-camera questions, A/B choices, freeze-frame predictions, 2–3 second countdowns, visual answer reveals and a final recall question. Platform quizzes/cards/end screens must be configured separately when publishing.

## Production truth and licensing
Mithi v2 Flash is listed under Apache-2.0, including commercial use; retain its license and acknowledgements when redistributing. It is a neural TTS model, not a human voice actor. Its model card notes flatter intonation than natural human speech and possible mispronunciation of uncommon words, so every language track must be listened to and reviewed before publication. No paid API or per-generation credits are required; GitHub Actions compute/time limits still apply.
