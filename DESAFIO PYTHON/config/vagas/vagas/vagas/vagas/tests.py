from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import Vaga


class VagaAPITests(APITestCase):
    def setUp(self):
        self.vaga_aberta = Vaga.objects.create(
            titulo="Dev Python", empresa="Tech Corp", descricao="Backend",
            salario=5000.00, modalidade="remoto", aberta=True
        )
        self.vaga_fechada = Vaga.objects.create(
            titulo="Dev Java", empresa="Old Corp", descricao="Backend",
            salario=4000.00, modalidade="presencial", aberta=False
        )
        self.list_url = reverse("vagas-list")
        self.detail_url = reverse("vagas-detail", kwargs={"pk": self.vaga_aberta.pk})
        self.resumo_url = reverse("resumo-vagas")
        self.encerrar_url = reverse("vagas-encerrar", kwargs={"pk": self.vaga_aberta.pk})

    def test_get_listar_vagas(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_post_criar_vaga(self):
        dados = {
            "titulo": "Dev Go", "empresa": "GoCorp", "descricao": "Backend",
            "salario": 6000.00, "modalidade": "remoto"
        }
        response = self.client.post(self.list_url, dados)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_put_atualizar_vaga(self):
        dados = {
            "titulo": "Dev Python Senior", "empresa": "Tech Corp",
            "descricao": "Backend", "salario": 8000.00, "modalidade": "remoto"
        }
        response = self.client.put(self.detail_url, dados)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_patch_atualizar_vaga(self):
        response = self.client.patch(self.detail_url, {"salario": 7000.00})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_delete_vaga(self):
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_validacao_salario_negativo(self):
        dados = {
            "titulo": "Dev Go", "empresa": "GoCorp", "descricao": "Backend",
            "salario": -100.00, "modalidade": "remoto"
        }
        response = self.client.post(self.list_url, dados)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validacao_titulo_curto(self):
        dados = {
            "titulo": "Dev", "empresa": "GoCorp", "descricao": "Backend",
            "salario": 6000.00, "modalidade": "remoto"
        }
        response = self.client.post(self.list_url, dados)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_filtro_modalidade_e_aberta(self):
        response = self.client.get(f"{self.list_url}?modalidade=remoto&aberta=true")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_filtro_aberta_invalido(self):
        response = self.client.get(f"{self.list_url}?aberta=banana")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_filtro_salario_invalido(self):
        response = self.client.get(f"{self.list_url}?salario_min=texto")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_resumo(self):
        response = self.client.get(self.resumo_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["total_vagas"], 2)
        self.assertEqual(response.data["vagas_abertas"], 1)
        self.assertEqual(response.data["media_salarial"], 4500.00)

    def test_encerrar_vaga(self):
        response = self.client.post(self.encerrar_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(Vaga.objects.get(pk=self.vaga_aberta.pk).aberta)

    def test_encerrar_vaga_duplicado(self):
        self.client.post(self.encerrar_url)
        response = self.client.post(self.encerrar_url)
        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)

    def test_id_inexistente(self):
        url = reverse("vagas-detail", kwargs={"pk": 9999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_metodo_nao_permitido(self):
        response = self.client.delete(self.encerrar_url)
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)