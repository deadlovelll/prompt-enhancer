from app.domain.document.model.model import Document


class DocumentMerger:
    
    """
    Класс для объединения результатов полнотекстового и векторного 
    поиск в единую структуру. Используется после того, как агрегатор 
    назначил векторным документам оценки (vector_score).
    """
    
    def merge(
        self,
        text_documents: list[Document],
        vector_documents: list[Document],
    ) -> dict[int, Document]:
        
        """
        Объединяет документы, полученные из двух поисковых систем:
        полнотекстовой и векторной.

        Поведение:
        - Все документы из полнотекстового поиска вносятся первыми.
        - Документы из векторного поиска добавляются, только если их 
        ещё нет.
        - Если документ присутствует в обоих результатах, его информация
          объединяется: добавляется или перезаписывается vector_score.

        Args:
            text_documents (list[Document]):
                Список документов с текстовым скором (text_score), 
                полученных полнотекстовым поиском (Elasticsearch).
            vector_documents (list[Document]):
                Список документов с vector_score, полученных векторным 
                поиском. Сами оценки векторного поиска должны быть 
                назначены заранее.

        Returns:
            dict[int, Document]:
                Словарь вида `{document_id: Document}`, содержащий 
                объединённые данные по каждому документу.
        """
        
        # Формируем мапу со всеми документами
        all_docs: dict[int, Document] = {}

        # Проходимся по всем релевантным документам,
        # полученными полнотекстовым поиском
        for doc in text_documents:
            # Вставляем документ в мапу
            all_docs[doc.document_id] = doc

        # Проходимся по всем релевантным документам,
        # полученными векторным поиском
        for doc in vector_documents:
            # Если документа еще нет в мапе 
            # - вставляем его
            if doc.document_id not in all_docs:
                all_docs[doc.document_id] = doc
            else:
                # Если он уже есть - добавляем к нему векторный скор
                all_docs[doc.document_id].vector_score = doc.vector_score
        
        # Возвращаем результат 
        return all_docs