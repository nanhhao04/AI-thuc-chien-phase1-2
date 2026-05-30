from src.chunking import compute_similarity
from src.embeddings import _mock_embed
pairs = [
    ('Vua Trần Nhân Tông là vị vua thứ ba của nhà Trần.', 'Trần Nhân Tông là hoàng đế thứ 3 triều Trần.'),
    ('Nhà Trần đánh thắng quân Nguyên Mông.', 'Quân dân Đại Việt chiến thắng giặc ngoại xâm phương Bắc.'),
    ('Python là ngôn ngữ lập trình.', 'Trần Hưng Đạo là vị tướng tài ba.'),
    ('Kinh đô của nhà Trần là Thăng Long.', 'Hà Nội ngày nay từng là Thăng Long.'),
    ('Lập trình hướng đối tượng rất phổ biến.', 'Nhà Trần có nhiều thành tựu về văn học.')
]
for s1, s2 in pairs:
    v1 = _mock_embed(s1)
    v2 = _mock_embed(s2)
    score = compute_similarity(v1, v2)
    print(f"{s1} | {s2} | {score:.3f}")
