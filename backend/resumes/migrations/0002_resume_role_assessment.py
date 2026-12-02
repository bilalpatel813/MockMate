from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("resumes", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="resumeanalysis",
            name="target_role",
            field=models.CharField(blank=True, default="General Software Developer", max_length=120),
        ),
        migrations.AddField(
            model_name="resumeanalysis",
            name="overall_score",
            field=models.PositiveSmallIntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="resumeanalysis",
            name="score_breakdown",
            field=models.JSONField(default=dict),
        ),
        migrations.AddField(
            model_name="resumeanalysis",
            name="weaknesses",
            field=models.JSONField(default=list),
        ),
        migrations.AddField(
            model_name="resumeanalysis",
            name="skill_gaps",
            field=models.JSONField(default=list),
        ),
        migrations.AddField(
            model_name="resumeanalysis",
            name="project_evaluations",
            field=models.JSONField(default=list),
        ),
        migrations.AddField(
            model_name="resumeanalysis",
            name="ats_feedback",
            field=models.JSONField(default=list),
        ),
        migrations.AddField(
            model_name="resumeanalysis",
            name="recommendations",
            field=models.JSONField(default=list),
        ),
        migrations.AddField(
            model_name="resumeanalysis",
            name="learning_roadmap",
            field=models.JSONField(default=list),
        ),
    ]
