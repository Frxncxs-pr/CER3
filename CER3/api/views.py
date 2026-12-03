from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.permissions import AllowAny

from turismo.models import Experiencia
from .serializers import ExperienciaSer

class VistaListaExpAPI(generics.ListAPIView):
    serializer_class = ExperienciaSer
    permission_classes = [AllowAny]
    http_method_names = ["get"]

    def get_queryset(self):
        queryset = Experiencia.objects.filter(publicada=True)
        categoria = self.request.query_params.get("categoria")
        if categoria:
            if categoria.isdigit():
                queryset = queryset.filter(categorias__id = int(categoria))
            else:
                queryset = queryset.filter(categorias__nombre__iexact=categoria)
        return queryset.distinct()

class VistaExpDetalleAPI(generics.RetrieveAPIView):
    serializer_class = ExperienciaSer
    permission_classes = [AllowAny]
    http_method_names = ["get"]

    def get_object(self):
        return get_object_or_404(
            Experiencia,
            pk=self.kwargs["pk"],
            publicada=True,
        )
        
    