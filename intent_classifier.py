# intent_classifier.py - ПОЛНОСТЬЮ ИСПРАВЛЕННАЯ ВЕРСИЯ
import pickle
import os
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.svm import SVC
from sklearn.feature_extraction.text import TfidfVectorizer

# ИСПРАВЛЕННЫЙ ИМПОРТ
from nlp_processor import NLPProcessor
from config import BOT_CONFIG


class IntentClassifier:
    def __init__(self):
        self.nlp = NLPProcessor()  # Теперь работает
        self.vectorizer = None
        self.classifier = None
        self.intent_examples = {}
        self.model_path = 'models/intent_model_advanced.pkl'
        self.vectorizer_path = 'models/vectorizer_advanced.pkl'

        self.prepare_data()

        if self.load_model():
            print("Модель загружена из файла")
        else:
            self.train_model()
            self.save_model()

    def prepare_data(self):
        """Подготовка данных для обучения"""
        self.X_text = []
        self.y = []

        for intent, intent_data in BOT_CONFIG['intents'].items():
            for example in intent_data['examples']:
                processed = self.nlp.process_input(example)
                if processed:
                    self.X_text.append(processed)
                    self.y.append(intent)
                    if intent not in self.intent_examples:
                        self.intent_examples[intent] = []
                    self.intent_examples[intent].append(processed)

        print(f"Подготовлено {len(self.X_text)} примеров для обучения")

    def train_model(self):
        """Обучение ансамбля моделей"""
        if not self.X_text:
            print("Нет данных для обучения!")
            return

        # Векторизация с разными параметрами
        self.vectorizer = TfidfVectorizer(
            analyzer='char',
            ngram_range=(2, 5),
            max_features=20000,
            sublinear_tf=True,
            lowercase=True
        )
        X = self.vectorizer.fit_transform(self.X_text)

        # Создаем ансамбль моделей
        self.classifier = VotingClassifier([
            ('rf', RandomForestClassifier(
                n_estimators=200,
                random_state=42,
                n_jobs=-1
            )),
            ('mlp', MLPClassifier(
                hidden_layer_sizes=(100, 50),
                max_iter=500,
                random_state=42,
                early_stopping=True
            )),
            ('svm', SVC(
                kernel='linear',
                C=1.0,
                probability=True,
                random_state=42
            ))
        ], voting='soft', n_jobs=-1)

        self.classifier.fit(X, self.y)
        print(f"✅ Ансамбль обучен на {len(self.X_text)} примерах")
        print(f"Классы: {self.classifier.classes_}")

    def classify(self, text):
        """Классификация текста с дополнительными проверками"""
        if not text or not self.classifier:
            return None

        try:
            processed = self.nlp.process_input(text)
            if not processed:
                return None

            # ===== БЫСТРЫЕ ПРОВЕРКИ (для ускорения) =====
            # Проверка на "как дела"
            if any(word in processed for word in ['как дела', 'как жизнь', 'как настроение']):
                return 'small_talk'

            # Проверка на приветствие
            if any(word in processed for word in ['привет', 'здравствуй', 'добрый день']):
                return 'hello'

            # Проверка на прощание
            if any(word in processed for word in ['пока', 'до свидания', 'до встречи']):
                return 'bye'

            # Проверка на благодарность
            if any(word in processed for word in ['спасибо', 'благодарю']):
                return 'thanks'

            # Проверка на проблемы с компьютером
            if any(word in processed for word in ['слома', 'не работ', 'завис', 'тормоз', 'перегрев']):
                return 'diagnostics'

            # ===== ML КЛАССИФИКАЦИЯ =====
            X = self.vectorizer.transform([processed])
            intent = self.classifier.predict(X)[0]

            # Проверка через расстояние Левенштейна
            if intent in self.intent_examples:
                best_score = 0
                for example in self.intent_examples[intent]:
                    distance = self.nlp.levenshtein_distance(processed, example)
                    if example:
                        score = 1 - (distance / max(len(processed), len(example)))
                        if score > best_score:
                            best_score = score

                # Если совпадение плохое - ищем лучшее среди других
                if best_score < 0.3:
                    best_intent = intent
                    best_score = 0
                    for other_intent, examples in self.intent_examples.items():
                        for example in examples:
                            distance = self.nlp.levenshtein_distance(processed, example)
                            if example:
                                score = 1 - (distance / max(len(processed), len(example)))
                                if score > best_score:
                                    best_score = score
                                    best_intent = other_intent

                    if best_score < 0.25:
                        return None
                    return best_intent

            return intent

        except Exception as e:
            print(f"Ошибка классификации: {e}")
            return None

    def save_model(self):
        """Сохранение модели"""
        try:
            os.makedirs('models', exist_ok=True)

            with open(self.model_path, 'wb') as f:
                pickle.dump(self.classifier, f)

            with open(self.vectorizer_path, 'wb') as f:
                pickle.dump(self.vectorizer, f)

            print("✅ Модель сохранена")
        except Exception as e:
            print(f"❌ Ошибка сохранения модели: {e}")

    def load_model(self):
        """Загрузка модели"""
        try:
            if os.path.exists(self.model_path) and os.path.exists(self.vectorizer_path):
                with open(self.model_path, 'rb') as f:
                    self.classifier = pickle.load(f)

                with open(self.vectorizer_path, 'rb') as f:
                    self.vectorizer = pickle.load(f)

                return True
        except Exception as e:
            print(f"❌ Ошибка загрузки модели: {e}")

        return False