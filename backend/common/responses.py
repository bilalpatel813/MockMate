from rest_framework.response import Response


def success_response(data=None, *, status=200, headers=None):
    return Response({"data": data}, status=status, headers=headers)
