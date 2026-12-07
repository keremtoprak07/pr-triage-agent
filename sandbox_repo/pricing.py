"""E-ticaret sepet fiyatlandırma ve indirim modülü."""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict


@dataclass
class CartItem:
    name: str
    price: float   # birim fiyat (TL)
    quantity: int


@dataclass
class Cart:
    items: Dict[str, CartItem] = field(default_factory=dict)

    def add_item(self, name: str, price: float, quantity: int) -> None:
        """Sepete ürün ekler veya mevcut ürünün adedini artırır."""
        if quantity <= 0:
            raise ValueError(f"quantity pozitif olmalı, alınan: {quantity}")
        if name in self.items:
            self.items[name].quantity += quantity
        else:
            self.items[name] = CartItem(name=name, price=price, quantity=quantity)

    def total(self) -> float:
        """Sepet toplamını döner (indirim uygulanmadan)."""
        return sum(item.price * item.quantity for item in self.items.values())

    def item_count(self) -> int:
        """Sepetteki toplam ürün adedini döner."""
        return sum(item.quantity for item in self.items.values())


def apply_discount(price: float, discount_rate: float) -> float:
    """Fiyata indirim oranı uygular.

    Args:
        price: Orijinal fiyat (>= 0).
        discount_rate: 0–1 arasında indirim oranı (örn. 0.20 → %20).

    Returns:
        İndirimli fiyat.
    """
    if not (0.0 <= discount_rate <= 1.0):
        raise ValueError(f"discount_rate 0–1 arasında olmalı, alınan: {discount_rate}")
    return price * (1 - discount_rate)


def cart_total_after_discount(cart: Cart, discount_rate: float) -> float:
    """Sepet toplamına indirim uygular ve sonucu döner."""
    return apply_discount(cart.total(), discount_rate)
