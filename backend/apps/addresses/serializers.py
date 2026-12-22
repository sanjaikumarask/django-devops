from rest_framework import serializers
from .models import Address

class AddressSerializer(serializers.ModelSerializer):
    name = serializers.CharField(required=False, write_only=True)
    phone = serializers.CharField(required=False, write_only=True)
    address_type = serializers.CharField(required=False)

    class Meta:
        model = Address
        fields = [
            'id', 'user', 'full_name', 'phone_number', 'name', 'phone',
            'address_line1', 'address_line2', 'city', 
            'state', 'pincode', 'country', 
            'address_type', 'is_default',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']
        extra_kwargs = {
            'full_name': {'required': False},
            'phone_number': {'required': False}
        }

    def validate(self, attrs):
        # Support either format
        if 'name' in attrs:
            attrs['full_name'] = attrs.pop('name')
        if 'phone' in attrs:
            attrs['phone_number'] = attrs.pop('phone')
            
        if 'address_type' in attrs and attrs['address_type']:
            attrs['address_type'] = attrs['address_type'].upper()

        if not self.instance:
            if not attrs.get('full_name'):
                raise serializers.ValidationError({"full_name": "Name is required."})
            if not attrs.get('phone_number'):
                raise serializers.ValidationError({"phone_number": "Phone number is required."})

        return super().validate(attrs)

    def to_representation(self, instance):
        ret = super().to_representation(instance)
        # Return what the frontend expects
        ret['name'] = ret.pop('full_name', None) or instance.full_name
        ret['phone'] = ret.pop('phone_number', None) or instance.phone_number
        if ret.get('address_type'):
            ret['address_type'] = ret['address_type'].capitalize()
        return ret


