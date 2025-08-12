import unittest
from transcribe import transcribe_audio

class TestTranscribe(unittest.TestCase):

    def test_transcribe_audio_valid(self):
        # Test with a valid audio file
        audio_file = 'data/uploads/test_audio.wav'
        expected_transcript = "This is a test transcript."
        transcript = transcribe_audio(audio_file)
        self.assertEqual(transcript, expected_transcript)

    def test_transcribe_audio_invalid(self):
        # Test with an invalid audio file
        audio_file = 'data/uploads/invalid_audio.wav'
        with self.assertRaises(FileNotFoundError):
            transcribe_audio(audio_file)

    def test_transcribe_audio_empty(self):
        # Test with an empty audio file
        audio_file = 'data/uploads/empty_audio.wav'
        expected_transcript = ""
        transcript = transcribe_audio(audio_file)
        self.assertEqual(transcript, expected_transcript)

if __name__ == '__main__':
    unittest.main()