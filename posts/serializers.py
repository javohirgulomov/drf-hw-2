from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Post
from datetime import date


# ─── PART 1: Registration ───────────────────────────────────────

class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField()
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)
    first_name = serializers.CharField()
    last_name = serializers.CharField()

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("This email is already taken.")
        return value

    def validate_password(self, value):
        if len(value) < 8:
            raise serializers.ValidationError("Password must be at least 8 characters.")
        if not any(char.isdigit() for char in value):
            raise serializers.ValidationError("Password must contain at least 1 number.")
        return value

    def validate(self, attrs):
        if attrs['password'] != attrs['confirm_password']:
            raise serializers.ValidationError("Passwords do not match.")
        return attrs

    def create(self, validated_data):
        validated_data.pop('confirm_password')  # remove before creating
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data['first_name'],
            last_name=validated_data['last_name'],
        )
        return user


# ─── PART 2: Profile ────────────────────────────────────────────

class UserProfileSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    username = serializers.CharField(read_only=True)
    email = serializers.EmailField(read_only=True)
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    date_joined = serializers.DateTimeField(read_only=True)
    full_name = serializers.SerializerMethodField()
    member_since_days = serializers.SerializerMethodField()

    @staticmethod
    def get_full_name(obj):
        return obj.first_name + " " + obj.last_name

    @staticmethod
    def get_member_since_days(obj):
        return (date.today() - obj.date_joined.date()).days


# ─── PART 3: Post with nested author ────────────────────────────

class PostSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    title = serializers.CharField(max_length=200)
    content = serializers.CharField()
    author = UserProfileSerializer(read_only=True)  # nested, read-only
    created_at = serializers.DateTimeField(read_only=True)

    def validate(self, attrs):
        request = self.context.get('request')
        if request and Post.objects.filter(
            title=attrs['title'],
            author=request.user
        ).exists():
            raise serializers.ValidationError(
                "You already have a post with this title."
            )
        return attrs

    def create(self, validated_data):
        request = self.context.get('request')
        return Post.objects.create(
            author=request.user,  # automatically set to logged-in user
            **validated_data
        )

    def update(self, instance, validated_data):
        instance.title = validated_data.get('title', instance.title)
        instance.content = validated_data.get('content', instance.content)
        instance.save()
        return instance