
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s"
)
LOGGER = logging.getLogger("checkout")

# -- MODEL --
@dataclass
class Order:
    """Menyimpan data pesanan pelanggan."""
    customer_name: str
    total_price: float
    status: str = "open"


# -- KODE BURUK (SEBELUM REFACTOR) --
class OrderManager:
    """Contoh kode sebelum refactor (melanggar SRP, OCP, DIP)."""

    def process_checkout(self, order: Order, payment_method: str):
        LOGGER.info(f"Memulai checkout untuk {order.customer_name}")

        if payment_method == "credit_card":
            LOGGER.info("Processing Credit Card")
        elif payment_method == "bank_transfer":
            LOGGER.info("Processing Bank Transfer")
        else:
            LOGGER.warning("Metode pembayaran tidak valid")
            return False

        LOGGER.info(f"Mengirim notifikasi ke {order.customer_name}")
        order.status = "paid"
        return True


# -- ABSTRAKSI --
class IPaymentProcessor(ABC):
    """Interface metode pembayaran."""

    @abstractmethod
    def process(self, order: Order) -> bool:
        pass


class INotificationService(ABC):
    """Interface layanan notifikasi."""

    @abstractmethod
    def send(self, order: Order):
        pass


# -- IMPLEMENTASI --
class CreditCardProcessor(IPaymentProcessor):
    """Pembayaran kartu kredit."""

    def process(self, order: Order) -> bool:
        LOGGER.info("Memproses pembayaran Kartu Kredit")
        return True


class QRISProcessor(IPaymentProcessor):
    """Pembayaran QRIS."""

    def process(self, order: Order) -> bool:
        LOGGER.info("Memproses pembayaran QRIS")
        return True


class EmailNotifier(INotificationService):
    """Notifikasi email."""

    def send(self, order: Order):
        LOGGER.info(f"Mengirim email konfirmasi ke {order.customer_name}")


# -- SERVICE --
class CheckoutService:
    """Mengelola proses checkout (SRP & DIP)."""

    def __init__(self, payment_processor: IPaymentProcessor,
                 notifier: INotificationService):
        self.payment_processor = payment_processor
        self.notifier = notifier

    def run_checkout(self, order: Order) -> bool:
        LOGGER.info(
            f"Memulai checkout untuk {order.customer_name}, "
            f"Total: {order.total_price}"
        )

        payment_success = self.payment_processor.process(order)

        if payment_success:
            order.status = "paid"
            self.notifier.send(order)
            LOGGER.info("Checkout berhasil. Status: PAID")
            return True

        LOGGER.warning("Checkout gagal")
        return False


# -- PROGRAM UTAMA --
if __name__ == "__main__":

    email_service = EmailNotifier()

    LOGGER.info("=== Skenario 1: Credit Card ===")
    andi_order = Order("Andi", 500000)
    checkout_cc = CheckoutService(CreditCardProcessor(), email_service)
    checkout_cc.run_checkout(andi_order)

    LOGGER.info("=== Skenario 2: QRIS (OCP) ===")
    budi_order = Order("Budi", 100000)
    checkout_qris = CheckoutService(QRISProcessor(), email_service)
    checkout_qris.run_checkout(budi_order)
