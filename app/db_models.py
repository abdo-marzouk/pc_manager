from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Device(Base):
    __tablename__ = "devices"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)
    lan_ip: Mapped[str | None]
    tailscale_ip: Mapped[str | None]
    mac_address: Mapped[str]
    broadcast_ip: Mapped[str | None]
    ssh_user: Mapped[str | None]
    ssh_port: Mapped[int] = mapped_column(default=22)
