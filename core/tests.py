from unittest.mock import Mock, patch

from django.test import SimpleTestCase, override_settings

from .utils.llm import OpenAIConfigurationError, evaluate_cv_with_llm


class LLMConfigurationTests(SimpleTestCase):
    @override_settings(OPENAI_API_KEY='')
    def test_missing_api_key_is_reported_only_when_analysis_runs(self):
        with self.assertRaisesRegex(OpenAIConfigurationError, 'OPENAI_API_KEY'):
            evaluate_cv_with_llm('CV de test', 'Python')

    @override_settings(OPENAI_API_KEY='test-key', OPENAI_MODEL='test-model')
    @patch('core.utils.llm.OpenAI')
    def test_analysis_requests_json_and_returns_normalized_data(self, openai_mock):
        response = Mock()
        response.choices = [Mock(message=Mock(content=(
            '{"score": 90, "strengths": ["Python"], "gap": []}'
        )))]
        openai_mock.return_value.chat.completions.create.return_value = response

        result = evaluate_cv_with_llm('Python', 'Python')

        self.assertEqual(result['score'], 100)
        self.assertEqual(result['strengths'], ['Python'])
        openai_mock.assert_called_once_with(api_key='test-key')
        call = openai_mock.return_value.chat.completions.create.call_args.kwargs
        self.assertEqual(call['model'], 'test-model')
        self.assertEqual(call['response_format'], {"type": "json_object"})
