from django.urls import path

from . import views

urlpatterns = [
    path("categories/", views.categories_view, name="quiz_categories"),
    path(
        "category/<int:category_id>/select/",
        views.subcategory_selection,
        name="subcategory_selection",
    ),
    path("quiz/start/", views.quiz_start, name="quiz_start"),
    path("quiz/submit/", views.quiz_submit, name="quiz_submit"),
    path("quiz/results/", views.quiz_results, name="quiz_results"),
    path(
        "ajax/generate-explanation/",
        views.generate_explanation_ajax,
        name="generate_explanation_ajax",
    ),
]
