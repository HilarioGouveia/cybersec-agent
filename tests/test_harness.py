import unittest
from unittest.mock import patch
from harness.engine import Session, route, build_context, read_project, call_llm, SKILLS


class TestHarness(unittest.TestCase):
    def test_routes(self):
        self.assertIn('log-analysis', route('Analise estes logs de autenticação'))
        self.assertIn('security-report', route('Crie um relatório executivo'))
        self.assertEqual(route('Olá'), [])

    def test_route_word_boundary(self):
        # Evita falso positivo de termos curtos em palavras compostas (ex.: "log" em "catálogo")
        self.assertNotIn('log-analysis', route('Mostre o catálogo de serviços'))

    def test_all_skills_load(self):
        for skill in SKILLS:
            self.assertIn('SKILL SELECIONADA: ' + skill, build_context([skill]))

    def test_dry_run(self):
        selected, answer = Session().ask('Analise estes logs')
        self.assertIn('log-analysis', selected)
        self.assertIn('SIMULAÇÃO', answer)

    def test_history(self):
        s = Session()
        s.ask('Olá')
        s.ask('Analise os logs')
        self.assertEqual(len(s.history), 4)

    def test_invalid_skill(self):
        with self.assertRaises(ValueError):
            Session().ask('teste', 'inexistente')

    def test_context_explicit(self):
        text = build_context(['security-code-review'])
        self.assertIn('owasp', text.lower())

    def test_provider_mock(self):
        with patch('harness.engine.call_llm', return_value='Resultado simulado') as mock:
            skills, answer = Session('ollama', 'test').ask('Analise logs')
            self.assertEqual(answer, 'Resultado simulado')
            self.assertTrue(mock.called)

    def test_read_project_blocks_traversal(self):
        with self.assertRaises(ValueError):
            read_project('../AGENTS.md')

    def test_call_llm_rejects_invalid_provider(self):
        with self.assertRaises(ValueError):
            call_llm([{'role': 'user', 'content': 'oi'}], 'desconhecido', 'modelo')

    def test_call_llm_rejects_http_remote(self):
        with self.assertRaises(ValueError):
            call_llm([{'role': 'user', 'content': 'oi'}], 'openai-compatible', 'modelo', 'http://example.com/v1/chat')

    def test_message_too_long(self):
        with self.assertRaises(ValueError):
            Session().ask('a' * 20001)


if __name__ == '__main__':
    unittest.main()
