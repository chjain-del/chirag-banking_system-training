from sqlalchemy import select, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.users.model import User
from app.modules.users.schema import StaffCreate, UserCreate, UserPartialUpdate, UserUpdate
from app.core.security import hash_password


class UserAlreadyExistsError(Exception):
    pass

#    Create the user 
def register_user(
    db: Session,
    user_data: UserCreate
) -> User:

    email = str(user_data.email).lower()

    # 1. Check whether email or phone already exists
    existing_user = db.scalar(
        select(User).where(
            or_(
                User.email == email,
                User.phone == user_data.phone
            )
        )
    )

    if existing_user:

        if existing_user.email == email:
            raise UserAlreadyExistsError(
                "Email is already registered"
            )

        raise UserAlreadyExistsError(
            "Phone number is already registered"
        )

    # 2. Hash password
    hashed_password = hash_password(
        user_data.password
    )

    # 3. Create User ORM object
    new_user = User(
        full_name=user_data.full_name,
        email=email,
        phone=user_data.phone,
        hashed_password=hashed_password,
    )

    # 4. Add user to database session
    db.add(new_user)

    try:

        # 5. Save user permanently
        db.commit()

    except IntegrityError:

        # Rollback failed transaction
        db.rollback()

        raise UserAlreadyExistsError(
            "Email or phone number is already registered"
        )

    # 6. Load generated database values
    db.refresh(new_user)

    return new_user


# get all user with pagination 
def get_all_users(
    db: Session, skip: int = 0, limit: int = 10
) -> list[User]:

    # 1. Prepare SELECT query
    query = select(User).order_by(User.id).offset(skip).limit(limit)

    # 2. Execute query and fetch all users
    users = db.scalars(query).all()

    # 3. Return users
    return users

# get user by id
def get_user_by_id(
    db: Session,
    user_id: int
) -> User | None:

    # 1. Find user using primary key
    user = db.get(User, user_id)

    # 2. Return user if found, otherwise None
    return user


def update_user(
    db: Session,
    user_id: int,
    user_data: UserUpdate
) -> User | None:

    # 1. Find user
    user = db.get(User, user_id)

    if user is None:
        return None

    # 2. Normalize email
    email = str(user_data.email).lower()

    # 3. Check duplicate email or phone
    existing_user = db.scalar(
        select(User).where(
            or_(
                User.email == email,
                User.phone == user_data.phone
            ),
            User.id != user_id
        )
    )

    if existing_user:
        if existing_user.email == email:
            raise UserAlreadyExistsError(
                "Email is already registered"
            )

        raise UserAlreadyExistsError(
            "Phone number is already registered"
        )

    # 4. Update user fields
    user.full_name = user_data.full_name
    user.email = email
    user.phone = user_data.phone

    try:
        # 5. Save changes
        db.commit()

    except IntegrityError:
        db.rollback()
        raise UserAlreadyExistsError(
            "Email or phone number is already registered"
        )

    # 6. Refresh user
    db.refresh(user)

    return user


def partial_update_user(
    db: Session,
    user_id: int,
    user_data: UserPartialUpdate
) -> User | None:

    # 1. Find user
    user = db.get(User, user_id)

    if user is None:
        return None

    # 2. Get only fields sent by client
    update_data = user_data.model_dump(exclude_unset=True)

    # 3. Normalize email if provided
    if "email" in update_data and update_data["email"] is not None:
        update_data["email"] = str(update_data["email"]).lower()

    # 4. Check duplicate email or phone
    if update_data:
        conditions = []

        if "email" in update_data:
            conditions.append(User.email == update_data["email"])

        if "phone" in update_data:
            conditions.append(User.phone == update_data["phone"])

        if conditions:
            existing_user = db.scalar(
                select(User).where(
                    or_(*conditions),
                    User.id != user_id
                )
            )

            if existing_user:
                if (
                    "email" in update_data
                    and existing_user.email == update_data["email"]
                ):
                    raise UserAlreadyExistsError(
                        "Email is already registered"
                    )

                raise UserAlreadyExistsError(
                    "Phone number is already registered"
                )

    # 5. Update only provided fields
    for field, value in update_data.items():
        setattr(user, field, value)

    try:
        # 6. Save changes
        db.commit()

    except IntegrityError:
        db.rollback()
        raise UserAlreadyExistsError(
            "Email or phone number is already registered"
        )

    # 7. Refresh user
    db.refresh(user)

    return user


def deactivate_user(
    db: Session,
    user_id: int
) -> User | None:

    # 1. Find user by ID
    user = db.get(User, user_id)

    if user is None:
        return None

    # 2. Check user status
    if not user.is_active:
        return user

    # 3. Deactivate user
    user.is_active = False

    try:
        # 4. Save changes
        db.commit()

    except IntegrityError:
        db.rollback()
        raise

    # 5. Refresh user
    db.refresh(user)

    return user


def activate_user(
    db: Session,
    user_id: int
) -> User | None:

    # 1. Find user by ID
    user = db.get(User, user_id)

    if user is None:
        return None

    # 2. Check user status
    if user.is_active:
        return user

    # 3. Activate user
    user.is_active = True

    try:
        # 4. Save changes
        db.commit()

    except IntegrityError:
        db.rollback()
        raise

    # 5. Refresh user
    db.refresh(user)

    return user



def get_active_users(
    db: Session
) -> list[User]:

    # 1. Prepare query to get only active users
    query = select(User).where(
        User.is_active == True
    ).order_by(User.id)

    # 2. Execute query and fetch all active users
    users = db.scalars(query).all()

    # 3. Return active users
    return users



def get_deactivated_users(db: Session) -> list[User]:

    query = select(User).where(
        User.is_active.is_(False)
    ).order_by(User.id)

    users = db.scalars(query).all()

    return users



def delete_user(db: Session, user_id: int) -> User | None:

    user = db.get(User, user_id)

    if user is None:
        return None

    try:
        db.delete(user)
        db.commit()

    except Exception:
        db.rollback()
        raise

    return user

def create_staff_user(
    db: Session,
    user_data: StaffCreate
) -> User:

    email = str(user_data.email).lower()

    # Check duplicate email or phone
    existing_user = db.scalar(
        select(User).where(
            or_(
                User.email == email,
                User.phone == user_data.phone
            )
        )
    )

    if existing_user:
        if existing_user.email == email:
            raise UserAlreadyExistsError(
                "Email is already registered"
            )

        raise UserAlreadyExistsError(
            "Phone number is already registered"
        )

    # Hash password
    hashed_password = hash_password(user_data.password)

    # Create Admin or Employee
    new_user = User(
        full_name=user_data.full_name,
        email=email,
        phone=user_data.phone,
        hashed_password=hashed_password,
        role=user_data.role,
    )

    db.add(new_user)

    try:
        db.commit()

    except IntegrityError:
        db.rollback()
        raise UserAlreadyExistsError(
            "Email or phone number is already registered"
        )

    db.refresh(new_user)

    return new_user