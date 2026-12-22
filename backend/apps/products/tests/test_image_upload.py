import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse


def generate_png():
    from io import BytesIO
    from PIL import Image

    buffer = BytesIO()
    Image.new("RGB", (100, 100), "white").save(
        buffer, format="PNG"
    )
    return buffer.getvalue()


@pytest.mark.django_db
def test_admin_image_upload(api_client, admin_user, vendor_user):
    api_client.force_authenticate(admin_user)

    vendor = vendor_user.vendor
    url = reverse("admin-products-list")

    image = SimpleUploadedFile(
        "test.png",
        generate_png(),
        content_type="image/png",
    )

    resp = api_client.post(
        url,
        {
            "vendor": vendor.id,
            "sku": "IMG-1",
            "name": "Image Product",
            "price": "9.99",
            "image": image,
        },
        format="multipart",
    )

    assert resp.status_code in (200, 201), resp.data
    assert resp.data["sku"] == "IMG-1"
