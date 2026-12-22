import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse


def generate_png():
    return (
        b"\x89PNG\r\n\x1a\n"
        b"\x00\x00\x00\rIHDR"
        b"\x00\x00\x00\x01\x00\x00\x00\x01"
        b"\x08\x02\x00\x00\x00\x90wS\xde"
        b"\x00\x00\x00\nIDATx\xdac`\x00\x00\x00\x02\x00\x01"
        b"\xe2!\xbc3\x00\x00\x00\x00IEND\xaeB`\x82"
    )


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

    assert resp.status_code in (200, 201)
    assert resp.data["sku"] == "IMG-1"
