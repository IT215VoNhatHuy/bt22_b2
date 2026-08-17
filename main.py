from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import Users
from schemas import UserRegister, UserLogin, TokenResponse, PrescriptionCreate
from security import hash_password, verify_password, create_access_token, get_current_user

Base.metadata.create_all(bind=engine)

app = FastAPI(title="MedCare System")

# Phần 1: Đăng ký tài khoản Nhân viên Y tế
@app.post("/api/v1/medical/register", status_code=status.HTTP_201_CREATED)
def register_medical_staff(user_data: UserRegister, db: Session = Depends(get_db)):
    existing_user = db.query(Users).filter(Users.username == user_data.username).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tài khoản này đã đăng ký rồi."
        )
    
    hashed_pwd = hash_password(user_data.password)
    new_user = Users(
        username=user_data.username,
        hashed_password=hashed_pwd,
        role=user_data.role
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return {
        "message": "Đăng ký thành công",
        "username": new_user.username,
        "role": new_user.role
    }

# Phần 2 & 3: Đăng nhập & Tạo JWT (20 phút)
@app.post("/api/v1/medical/login", response_model=TokenResponse)
def login_medical_staff(user_data: UserLogin, db: Session = Depends(get_db)):
    user = db.query(Users).filter(Users.username == user_data.username).first()
    
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Thông tin đăng nhập không chính xác",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    if not user or not verify_password(user_data.password, user.hashed_password):
        raise credentials_exception
    
    token = create_access_token(
        data={
            "sub": user.username,
            "role": user.role
        },
        expires_minutes=20
    )
    
    return {
        "access_token": token,
        "token_type": "bearer"
    }

# Phần 4: Ký đơn thuốc (Chỉ dành cho Bác sĩ)
@app.post("/api/v1/prescriptions", status_code=status.HTTP_201_CREATED)
def create_prescription(
    prescription: PrescriptionCreate,
    current_user: dict = Depends(get_current_user)
):
    if current_user.get("role") != "doctor":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Không đủ quyền hạn"
        )
        
    return {
        "message": "Ký và tạo đơn thuốc thành công",
        "doctor": current_user.get("sub"),
        "data": prescription
    }

# Phần 4: Xem đơn thuốc (Bác sĩ & Dược sĩ)
@app.get("/api/v1/prescriptions/view")
def view_prescriptions(current_user: dict = Depends(get_current_user)):
    user_role = current_user.get("role")
    if user_role not in ["doctor", "pharmacist"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Không đủ quyền hạn"
        )
        
    return {
        "message": "Danh sách đơn thuốc",
        "accessed_by": current_user.get("sub"),
        "role": user_role,
        "prescriptions": []
    }