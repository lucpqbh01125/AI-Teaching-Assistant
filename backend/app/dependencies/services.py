"""FastAPI Dependency Injection providers for Repositories and Services."""

from fastapi import Depends
from sqlalchemy.orm import Session

from database.session import SessionLocal
from dependencies.deps import get_db
from repositories import (
    DocumentRepository,
    EventRepository,
    FolderRepository,
    MessageRepository,
    NotificationRepository,
    StatsRepository,
    SupportTicketRepository,
    TemplateRepository,
    UserRepository,
)
from repositories.interfaces import (
    DocumentRepositoryInterface,
    EventRepositoryInterface,
    FolderRepositoryInterface,
    MessageRepositoryInterface,
    NotificationRepositoryInterface,
    StatsRepositoryInterface,
    SupportTicketRepositoryInterface,
    TemplateRepositoryInterface,
    UserRepositoryInterface,
)
from services import (
    AuthService,
    ChatbotService,
    DocumentService,
    EventService,
    FileService,
    FolderContentService,
    FolderService,
    MessageService,
    NotificationService,
    ReminderService,
    StatsService,
    SupportService,
    TemplateService,
    TrashService,
    UserService,
)
from services.interfaces import (
    AuthServiceInterface,
    ChatbotServiceInterface,
    DocumentServiceInterface,
    EventServiceInterface,
    FileServiceInterface,
    FolderContentServiceInterface,
    FolderServiceInterface,
    MessageServiceInterface,
    NotificationServiceInterface,
    ReminderServiceInterface,
    StatsServiceInterface,
    SupportServiceInterface,
    TemplateServiceInterface,
    TrashServiceInterface,
    UserServiceInterface,
)


# ---------------------------------------------------------------------------
# Repository Providers
# ---------------------------------------------------------------------------


def get_user_repository(db: Session = Depends(get_db)) -> UserRepositoryInterface:
    return UserRepository(db)


def get_document_repository(
    db: Session = Depends(get_db),
) -> DocumentRepositoryInterface:
    return DocumentRepository(db)


def get_folder_repository(db: Session = Depends(get_db)) -> FolderRepositoryInterface:
    return FolderRepository(db)


def get_event_repository(db: Session = Depends(get_db)) -> EventRepositoryInterface:
    return EventRepository(db)


def get_notification_repository(
    db: Session = Depends(get_db),
) -> NotificationRepositoryInterface:
    return NotificationRepository(db)


def get_template_repository(
    db: Session = Depends(get_db),
) -> TemplateRepositoryInterface:
    return TemplateRepository(db)


def get_message_repository(db: Session = Depends(get_db)) -> MessageRepositoryInterface:
    return MessageRepository(db)


def get_stats_repository(db: Session = Depends(get_db)) -> StatsRepositoryInterface:
    return StatsRepository(db)


def get_support_ticket_repository(
    db: Session = Depends(get_db),
) -> SupportTicketRepositoryInterface:
    return SupportTicketRepository(db)


# ---------------------------------------------------------------------------
# Service Providers
# ---------------------------------------------------------------------------


def get_auth_service(
    user_repo: UserRepositoryInterface = Depends(get_user_repository),
) -> AuthServiceInterface:
    return AuthService(user_repo)


def get_user_service(
    user_repo: UserRepositoryInterface = Depends(get_user_repository),
) -> UserServiceInterface:
    return UserService(user_repo)


def get_document_service(
    document_repo: DocumentRepositoryInterface = Depends(get_document_repository),
    folder_repo: FolderRepositoryInterface = Depends(get_folder_repository),
) -> DocumentServiceInterface:
    return DocumentService(document_repo, folder_repo)


def get_folder_service(
    folder_repo: FolderRepositoryInterface = Depends(get_folder_repository),
    document_repo: DocumentRepositoryInterface = Depends(get_document_repository),
) -> FolderServiceInterface:
    return FolderService(folder_repo, document_repo)


def get_folder_content_service(
    folder_repo: FolderRepositoryInterface = Depends(get_folder_repository),
    document_repo: DocumentRepositoryInterface = Depends(get_document_repository),
) -> FolderContentServiceInterface:
    return FolderContentService(folder_repo, document_repo)


def get_event_service(
    event_repo: EventRepositoryInterface = Depends(get_event_repository),
) -> EventServiceInterface:
    return EventService(event_repo)


def get_notification_service(
    notification_repo: NotificationRepositoryInterface = Depends(
        get_notification_repository
    ),
    event_repo: EventRepositoryInterface = Depends(get_event_repository),
    user_repo: UserRepositoryInterface = Depends(get_user_repository),
) -> NotificationServiceInterface:
    return NotificationService(notification_repo, event_repo, user_repo)


def get_support_service(
    support_repo: SupportTicketRepositoryInterface = Depends(
        get_support_ticket_repository
    ),
) -> SupportServiceInterface:
    return SupportService(support_repo)


def get_template_service(
    template_repo: TemplateRepositoryInterface = Depends(get_template_repository),
) -> TemplateServiceInterface:
    return TemplateService(template_repo)


def get_message_service(
    message_repo: MessageRepositoryInterface = Depends(get_message_repository),
) -> MessageServiceInterface:
    return MessageService(message_repo)


def get_stats_service(
    stats_repo: StatsRepositoryInterface = Depends(get_stats_repository),
) -> StatsServiceInterface:
    return StatsService(stats_repo)


def get_trash_service(
    document_repo: DocumentRepositoryInterface = Depends(get_document_repository),
    folder_repo: FolderRepositoryInterface = Depends(get_folder_repository),
) -> TrashServiceInterface:
    return TrashService(document_repo, folder_repo)


def get_file_service() -> FileServiceInterface:
    return FileService()


def get_reminder_service(
    event_repo: EventRepositoryInterface = Depends(get_event_repository),
    user_repo: UserRepositoryInterface = Depends(get_user_repository),
    notification_repo: NotificationRepositoryInterface = Depends(
        get_notification_repository
    ),
) -> ReminderServiceInterface:
    return ReminderService(event_repo, user_repo, notification_repo)


def get_chatbot_service(
    message_repo: MessageRepositoryInterface = Depends(get_message_repository),
    document_repo: DocumentRepositoryInterface = Depends(get_document_repository),
    event_repo: EventRepositoryInterface = Depends(get_event_repository),
) -> ChatbotServiceInterface:
    return ChatbotService(
        message_repo,
        document_repo,
        event_repo,
        session_factory=SessionLocal,
    )


def get_chatbot_service_detached() -> ChatbotServiceInterface:
    """Provide ChatbotService backed exclusively by short-lived sessions (zero request-scoped DB hold)."""
    return ChatbotService(
        message_repo=None,
        document_repo=None,
        event_repo=None,
        session_factory=SessionLocal,
    )
