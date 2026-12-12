# Информационная модель (проект)

| Сущность | Минимальные поля | Инвариант |
|---|---|---|
| Context | source, scope, platform | Явный контекст |
| Observation | key, value, source, kind | Стабильный ключ, исходное значение сохранено |
| Snapshot | schema_version, context, observations | Уникальные ключи либо явный конфликт |
| Manifest | schema_version, requirements | Требуемое, не фактическое состояние |
| Finding | key, status, expected, actual, evidence | UNKNOWN при недостатке данных |
| Evidence | source, locator | Проверяемый источник |
| Hypothesis | finding IDs, rationale | Не доказанная причина |
| Report | findings, context | Не скрывает неизвестность |

Типы значений и сериализация ещё не утверждены. Для частот фиксировать единицы; рассчитанное, измеренное и прочитанное различать. PATH сохраняет порядок, дубликаты и пустые элементы; нормализация не уничтожает исходные данные. FAIL доминирует над UNKNOWN, затем PASS; пустой набор UNKNOWN.
