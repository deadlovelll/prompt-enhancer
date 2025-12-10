import unittest

from app.domain.document.model.model import Document
from infra.utils.cross_encoder import CrossEncoder


class TestCrossEncoder(unittest.TestCase):
    
    def setUp(self) -> None:
        self.ce: CrossEncoder = CrossEncoder()
        return super().setUp()
    
    def get_doc(
        self,
        id: int,
        document_id: int,
        content: str
    ) -> Document:
        
        doc: Document = Document(
            id=id, 
            content=content, 
            document_id=document_id,
        )
        return doc
    
    def test_ranks_similarity_with_simalar_texts(self) -> None:
        query: str = "Как приготовить шоколадный торт?"
        docs: list[Document] = [
            self.get_doc(
                1, 
                1,
                "Пошаговый рецепт приготовления шоколадного торта.",
            ),
            self.get_doc(
                2, 
                1,
                "Как испечь торт с какао и шоколадом.",
            ),
            self.get_doc(
                3, 
                1,
                "Алгоритмы машинного обучения и оптимизация моделей.",
            ),
        ]
        scores: list[float] = self.ce.get_scores(docs, query)
        self.assertTrue(scores[0] > scores[2])
        self.assertTrue(scores[1] > scores[2])
        
    def test_empty_list(self) -> None:
        query: str = "Тестовый запрос"
        docs: list[Document] = []
        scores: list[float] = self.ce.get_scores(docs, query)
        self.assertEqual(scores, [])
        
    def test_ranking_strength(self) -> None:
        query: str = "Как обучить нейронную сеть?"

        docs: list[Document] = [
            self.get_doc(
                1, 
                1,
                "Для обучения нейронных сетей часто используют GPU.",
            ),
            self.get_doc(
                2,
                2,
                "Нейронная сеть — это модель машинного обучения.",
            ),
            self.get_doc(
                3, 
                3,
                "Последние новости чемпионата России по футболу."
            ),
        ]

        scores: list[float] = self.ce.get_scores(docs, query)
        self.assertTrue(scores[0] > scores[2])
        self.assertTrue(scores[1] > scores[2])
        self.assertTrue(max(scores[0], scores[1]) > scores[2])