from rest_framework import viewsets, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db.models import Sum
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404

from .models import WasteSubmission, UserProgress
from .serializers import WasteSubmissionSerializer, UserSignupSerializer, DashboardSerializer

# For certificate
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from django.http import HttpResponse
import io, datetime, math


# Waste Submission CRUD
class WasteSubmissionViewSet(viewsets.ModelViewSet):
    serializer_class = WasteSubmissionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return WasteSubmission.objects.filter(user=self.request.user)


# Signup API
@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def signup(request):
    serializer = UserSignupSerializer(data=request.data)
    if serializer.is_valid():
        username = serializer.validated_data["username"].strip()
        email = serializer.validated_data["email"].strip().lower()

        if User.objects.filter(username__iexact=username).exists():
            return Response({"error": "Username already exists"}, status=status.HTTP_400_BAD_REQUEST)

        if User.objects.filter(email__iexact=email).exists():
            return Response({"error": "Email already exists"}, status=status.HTTP_400_BAD_REQUEST)

        user = User.objects.create_user(
            username=username,
            email=email,
            password=serializer.validated_data["password"]
        )
        # Create UserProgress
        UserProgress.objects.create(user=user)

        return Response(
            {
                "message": "User created successfully",
                "user_id": user.id,
                "username": user.username,
                "email": user.email,
                "date_joined": user.date_joined,
            },
            status=status.HTTP_201_CREATED
        )

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# Dashboard API
@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def dashboard(request, user_id):
    if request.user.id != int(user_id):
        return Response({"error": "Unauthorized"}, status=status.HTTP_403_FORBIDDEN)

    total_weight = WasteSubmission.objects.filter(user=request.user).aggregate(Sum("weight_kg"))["weight_kg__sum"] or 0
    total_points = float(total_weight)

    progress_obj, _ = UserProgress.objects.get_or_create(user=request.user)
    goal_reached = False

    if total_points >= progress_obj.current_goal:
        progress_obj.last_completed_goal = progress_obj.current_goal
        progress_obj.current_goal += 100
        progress_obj.save()
        goal_reached = True

    progress = min((total_points / progress_obj.current_goal) * 100, 100)

    data = {
        "totalWeight": total_weight,
        "totalPoints": total_points,
        "currentGoal": progress_obj.current_goal,
        "lastCompletedGoal": progress_obj.last_completed_goal,
        "progress": progress,
        "goalReached": goal_reached,
    }

    serializer = DashboardSerializer(data)
    return Response(serializer.data)


# Leaderboard API
@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def leaderboard(request):
    users = (
        User.objects.all()
        .annotate(total_weight=Sum("wastesubmission__weight_kg"))
        .annotate(total_points=Sum("wastesubmission__weight_kg"))
        .order_by("-total_points")
    )

    data = []
    rank = 1
    for user in users:
        data.append({
            "userId": user.id,
            "name": user.username,
            "totalPoints": float(user.total_points or 0),
            "totalWeight": float(user.total_weight or 0),
            "rank": rank,
        })
        rank += 1

    return Response(data)


# Profile API
@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def me(request):
    total_weight = WasteSubmission.objects.filter(user=request.user).aggregate(Sum("weight_kg"))["weight_kg__sum"] or 0
    total_points = float(total_weight)

    return Response({
        "id": request.user.id,
        "username": request.user.username,
        "email": request.user.email,
        "date_joined": request.user.date_joined,
        "total_points": total_points,
        "total_weight": total_weight,
    })


# 🎨 Certificate API (Landscape + Curved Seal)
@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def certificate(request):
    progress_obj = get_object_or_404(UserProgress, user=request.user)

    if progress_obj.last_completed_goal == 0:
        return Response({"error": "No goal completed yet"}, status=status.HTTP_400_BAD_REQUEST)

    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=landscape(A4))
    width, height = landscape(A4)

    # Background box
    p.setFillColor(colors.whitesmoke)
    p.rect(50, 50, width-100, height-100, fill=True, stroke=False)

    # Border
    p.setStrokeColor(colors.darkgreen)
    p.setLineWidth(4)
    p.rect(40, 40, width-80, height-80)

    # Title
    p.setFont("Helvetica-Bold", 34)
    p.setFillColor(colors.darkblue)
    p.drawCentredString(width / 2, height - 120, "Certificate of Achievement")

    # Subtitle
    p.setFont("Helvetica", 18)
    p.setFillColor(colors.black)
    p.drawCentredString(width / 2, height - 170, "This certificate is proudly presented to")

    # Username
    p.setFont("Helvetica-Bold", 26)
    p.setFillColor(colors.darkred)
    p.drawCentredString(width / 2, height - 220, request.user.username)

    # Description
    p.setFont("Helvetica", 16)
    p.setFillColor(colors.black)
    p.drawCentredString(width / 2, height - 270,
                        f"For successfully reaching {progress_obj.last_completed_goal} points")

    # Project name
    p.setFont("Helvetica-Oblique", 14)
    p.setFillColor(colors.black)
    p.drawCentredString(width / 2, height - 310, "Trash to Treasure Project")

    # Date
    today = datetime.date.today().strftime("%B %d, %Y")
    p.setFont("Helvetica", 14)
    p.drawCentredString(width / 2, 140, f"Awarded on {today}")

    # Signature line
    p.line(width/2-120, 110, width/2+120, 110)
    p.setFont("Helvetica", 12)
    p.drawCentredString(width/2, 90, "Authorized by Trash to Treasure")

    # Seal / Badge (bottom-right)
    seal_x, seal_y, radius = width - 150, 140, 60
    p.setFillColor(colors.gold)
    p.circle(seal_x, seal_y, radius, fill=True, stroke=False)

    # Curved text around seal
    seal_text = "CERTIFIED ACHIEVEMENT"
    angle_step = 360 / len(seal_text)

    p.setFont("Helvetica-Bold", 10)
    p.setFillColor(colors.black)

    for i, char in enumerate(seal_text):
        angle = i * angle_step
        rad = math.radians(angle)
        x = seal_x + radius * math.cos(rad)
        y = seal_y + radius * math.sin(rad)

        p.saveState()
        p.translate(x, y)
        p.rotate(angle + 90)
        p.drawString(0, 0, char)
        p.restoreState()

    # Inner label
    p.setFont("Helvetica-Bold", 12)
    p.drawCentredString(seal_x, seal_y-5, "✔")

    p.showPage()
    p.save()

    buffer.seek(0)
    response = HttpResponse(buffer, content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="certificate_{request.user.username}.pdf"'
    return response
