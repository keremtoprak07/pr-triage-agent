"""
sandbox_repo/pricing.py için birim testleri.

BUG #1 testi: apply_discount — %20 indirim 80 TL vermeli, 120 TL veriyor → FAIL
BUG #2 testi: add_item — negatif adet ValueError fırlatmalı → FAIL
"""

import pytest
from sandbox_repo.pricing import Cart, apply_discount, cart_total_after_discount


# ── BUG #1: indirim hesaplama ──────────────────────────────────────────────────

class TestApplyDiscount:
    def test_twenty_percent_off(self):
        """100 TL ürüne %20 indirim → 80 TL."""
        # apply_discount(100, 0.20) → 100 * (1 - 0.20) = 80.0
        result = apply_discount(100.0, 0.20)
        assert result == pytest.approx(80.0), (
            f"BUG #1: Beklenen 80.0, alınan {result}. "
            "İndirim oranı (1-rate) yerine (1+rate) ile çarpılıyor."
        )

    def test_zero_discount_unchanged(self):
        """Sıfır indirimde fiyat değişmemeli."""
        assert apply_discount(50.0, 0.0) == pytest.approx(50.0)

    def test_full_discount_free(self):
        """Tam indirimde (%100) fiyat 0 olmalı."""
        assert apply_discount(200.0, 1.0) == pytest.approx(0.0)

    def test_invalid_rate_raises(self):
        """1'den büyük oran ValueError fırlatmalı."""
        with pytest.raises(ValueError):
            apply_discount(100.0, 1.5)

    def test_negative_rate_raises(self):
        """Negatif oran ValueError fırlatmalı."""
        with pytest.raises(ValueError):
            apply_discount(100.0, -0.1)


# ── BUG #2: negatif adet kontrolü ─────────────────────────────────────────────

class TestCart:
    def test_add_item_basic(self):
        """Geçerli ürün eklenebilmeli."""
        cart = Cart()
        cart.add_item("elma", 3.0, 5)
        assert cart.item_count() == 5
        assert cart.total() == pytest.approx(15.0)

    def test_add_item_negative_quantity_raises(self):
        """Negatif adet ValueError fırlatmalı.

        BUG #2: add_item() negatif quantity'ye izin veriyor → test FAIL.
        """
        cart = Cart()
        with pytest.raises(ValueError, match="quantity"):
            cart.add_item("elma", 3.0, -2)

    def test_add_item_zero_quantity_raises(self):
        """Sıfır adet ValueError fırlatmalı."""
        cart = Cart()
        with pytest.raises(ValueError, match="quantity"):
            cart.add_item("elma", 3.0, 0)

    def test_duplicate_item_accumulates(self):
        """Aynı ürün iki kez eklenince adetler toplanmalı."""
        cart = Cart()
        cart.add_item("armut", 5.0, 2)
        cart.add_item("armut", 5.0, 3)
        assert cart.item_count() == 5
        assert cart.total() == pytest.approx(25.0)

    def test_cart_total_after_discount(self):
        """Sepet toplamına %10 indirim doğru uygulanmalı."""
        cart = Cart()
        cart.add_item("kitap", 100.0, 1)
        result = cart_total_after_discount(cart, 0.10)
        assert result == pytest.approx(90.0), (
            f"BUG #1 de burada görünür: Beklenen 90.0, alınan {result}."
        )
