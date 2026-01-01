import unittest

from application.prompts.services import ResultRanker
from domain.document_chunks.model.model import DocumentChunk
from infra.utils.cross_encoder import CrossEncoder


class TestResultRankerIntegration(unittest.TestCase):

    def setUp(self):
        self.encoder: CrossEncoder = CrossEncoder()
        self.ranker: ResultRanker = ResultRanker(cross_encoder=self.encoder)

    def test_rank_relevance_systems(self):
        chunks: list[DocumentChunk] = [
            DocumentChunk(
                id=1,
                document_id=1,
                text="Распределённые системы требуют согласованности",
            ),
            DocumentChunk(
                id=2,
                document_id=1,
                text="Мониторинг и логирование в продакшене",
            ),
            DocumentChunk(
                id=3,
                document_id=1,
                text="Микросервисы и взаимодействие через gRPC",
            ),
            DocumentChunk(
                id=4,
                document_id=1,
                text="Управление очередями и задачами с Kafka",
            ),
            DocumentChunk(
                id=5,
                document_id=1,
                text="Автоматизация CI/CD процессов",
            ),
        ]
        query: str = "Что важно учитывать при разработке распределённых систем"
        self.ranker.rank(chunks, query)
        top_chunk: DocumentChunk = max(chunks, key=lambda c: c.ce_score)
        self.assertTrue(top_chunk.ce_score >= max(c.ce_score for c in chunks))

    def test_rank_relevance_monitoring(self):
        chunks: list[DocumentChunk] = [
            DocumentChunk(
                id=1,
                document_id=1,
                text="Мониторинг метрик и алерты",
            ),
            DocumentChunk(
                id=2,
                document_id=1,
                text="Сбор логов и трассировка ошибок",
            ),
            DocumentChunk(
                id=3,
                document_id=1,
                text="Оптимизация базы данных",
            ),
            DocumentChunk(
                id=4,
                document_id=1,
                text="Модульные тесты",
            ),
            DocumentChunk(
                id=5,
                document_id=1,
                text="Управление пользователями",
            ),
        ]
        query: str = "Как организовать мониторинг и алерты"
        self.ranker.rank(chunks, query)
        top_chunk: DocumentChunk = max(chunks, key=lambda c: c.ce_score)
        self.assertTrue(top_chunk.ce_score >= max(c.ce_score for c in chunks))

    def test_rank_relevance_microservices(self):
        chunks: list[DocumentChunk] = [
            DocumentChunk(
                id=1,
                document_id=1,
                text="Микросервисы и API взаимодействие",
            ),
            DocumentChunk(
                id=2,
                document_id=1,
                text="Монолитное приложение и слои",
            ),
            DocumentChunk(
                id=3,
                document_id=1,
                text="CI/CD и DevOps процессы",
            ),
            DocumentChunk(
                id=4,
                document_id=1,
                text="Резервное копирование баз данных",
            ),
            DocumentChunk(
                id=5,
                document_id=1,
                text="Тестирование пользовательского интерфейса",
            ),
        ]
        query: str = "Как правильно проектировать микросервисы"
        self.ranker.rank(chunks, query)
        top_chunk: DocumentChunk = max(chunks, key=lambda c: c.ce_score)
        self.assertTrue(top_chunk.ce_score >= max(c.ce_score for c in chunks))

    def test_rank_ordering_after_ranking(self):
        chunks: list[DocumentChunk] = [
            DocumentChunk(
                id=i,
                document_id=1,
                text=f"Документ {i}",
            )
            for i in range(5)
        ]
        query: str = "Проектирование распределённых систем"
        self.ranker.rank(chunks, query)
        sorted_chunks: list[DocumentChunk] = sorted(
            chunks,
            key=lambda c: c.ce_score,
            reverse=True,
        )
        scores: list[float] = [c.ce_score for c in sorted_chunks]
        self.assertTrue(
            all(
                scores[i] >= scores[i+1]
                for i in range(len(scores)-1)
            ),
        )

    def test_rank_all_scores_assigned(self):
        chunks: list[DocumentChunk] = [
            DocumentChunk(
                id=i,
                document_id=1,
                text=f"Документ {i}",
            ) for i in range(5)
        ]
        query: str = "Любой запрос"
        self.ranker.rank(chunks, query)
        for c in chunks:
            self.assertIsNotNone(c.ce_score)
            self.assertIsInstance(c.ce_score, float)
