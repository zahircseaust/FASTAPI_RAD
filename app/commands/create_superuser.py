from database.session import SessionLocal
from database.base import Base
from models.role import Role
from models.permission import Permission
from models.user import User
from auth.password import get_password_hash
from config.settings import settings
from sqlalchemy.exc import IntegrityError
from database.session import engine

def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # Roles
        admin = db.query(Role).filter(Role.name=='admin').first()
        if not admin:
            admin = Role(name='admin'); db.add(admin)
        manager = db.query(Role).filter(Role.name=='manager').first()
        if not manager:
            manager = Role(name='manager'); db.add(manager)
        viewer = db.query(Role).filter(Role.name=='viewer').first()
        if not viewer:
            viewer = Role(name='viewer'); db.add(viewer)
        db.commit()

        # Permissions
        perms = ['users.create','users.read','users.update','users.delete','roles.manage']
        for pname in perms:
            p = db.query(Permission).filter(Permission.name==pname).first()
            if not p:
                p = Permission(name=pname); db.add(p)
        db.commit()

        # assign all perms to admin role
        admin = db.query(Role).filter(Role.name=='admin').first()
        if admin:
            all_perms = db.query(Permission).all()
            admin.permissions = all_perms
            db.commit()

        # create admin user
        admin_user = db.query(User).filter(User.email==settings.ADMIN_EMAIL).first()
        if not admin_user:
            u = User(email=settings.ADMIN_EMAIL, password=get_password_hash(settings.ADMIN_PASSWORD))
            u.roles = [admin]
            db.add(u)
            db.commit()
            print("Admin created:", settings.ADMIN_EMAIL)
        else:
            print("Admin exists")
    finally:
        db.close()

if __name__ == "__main__":
    seed()
