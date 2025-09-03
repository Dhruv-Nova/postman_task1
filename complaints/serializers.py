from rest_framework import serializers
from .models import Complaint

class ComplaintSerializer(serializers.ModelSerializer):
    class Meta:
        model = Complaint
        fields = ['id', 'title', 'description', 'status', 'created_at']
        read_only_fields = ['status', 'created_at']

    def validate(self, data):
        """
        Validates the post data for creating a new complaint.
        """
        if not data.get('title'):
            raise serializers.ValidationError("Title cannot be empty.")
        if not data.get('description'):
            raise serializers.ValidationError("Description cannot be empty.")
        return data

class AdminComplaintSerializer(serializers.ModelSerializer):
    student_email = serializers.EmailField(source='student.email', read_only=True)
    
    class Meta:
        model = Complaint
        fields = ['id', 'student', 'student_email', 'title', 'description', 'status', 'created_at', 'updated_at']
        read_only_fields = ['student', 'created_at']

    def validate(self, data):
        """
        Validates the data for admin modifications.
        """
        if 'status' in data and data['status'] not in ['Pending', 'In Progress', 'Resolved']:
            raise serializers.ValidationError("Invalid status value.")
        return data