from django.db import models
from django.conf import settings
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager


class UserManager(BaseUserManager):
    def _create_user(self, name, account_id, password, **extra_fields):
        user = self.model(name=name, account_id=account_id, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)

        return user

    def create_user(self, name, account_id , password=None, **extra_fields):
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('is_superuser', False)
        extra_fields.setdefault('is_staff', False)
        return self._create_user(
            name=name,
            account_id=account_id,
            password=password,
            **extra_fields,
        )

    def create_superuser(self, name, account_id, password, **extra_fields):
        extra_fields['is_active'] = True
        extra_fields['is_admin'] = True
        extra_fields['is_staff'] = True
        return self._create_user(
            name=name,
            account_id=account_id,
            password=password,
            **extra_fields,
        )


class Tag(models.Model):
    name = models.CharField(max_length=50, verbose_name="タグ名")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='tags',
        verbose_name="ユーザー",
        null=True,
        blank=True,
    )

    class Meta:
        unique_together = ('name', 'user')
        verbose_name = "タグ"
        verbose_name_plural = "タグ"

    def __str__(self):
        return self.name


class LearningRecord(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='learning_records',
        verbose_name="ユーザー",
        null=True,
        blank=True,
    )
    title = models.CharField(max_length=100, verbose_name="タイトル")
    content = models.CharField(max_length=100, verbose_name="学習内容")
    category = models.CharField(max_length=100, verbose_name="カテゴリ")
    duration = models.FloatField(verbose_name="学習時間")
    date = models.DateField(verbose_name="学習日")
    memo = models.TextField(max_length=300, verbose_name="学習メモ")
    tags = models.ManyToManyField(Tag, blank=True, related_name='records', verbose_name="タグ")

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return self.title


class StudyGoal(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='study_goals',
        verbose_name="ユーザー",
    )
    title = models.CharField(max_length=100, verbose_name="目標タイトル")
    target_hours = models.FloatField(verbose_name="目標時間（時間）")
    year = models.IntegerField(verbose_name="年")
    month = models.IntegerField(verbose_name="月")

    class Meta:
        ordering = ['-year', '-month']
        verbose_name = "学習目標"
        verbose_name_plural = "学習目標"

    def __str__(self):
        return f"{self.year}年{self.month}月: {self.title}"


class User(AbstractBaseUser):
    account_id = models.CharField(max_length=100, verbose_name="アカウントID", unique=True)
    password = models.CharField(max_length=100, verbose_name="パスワード")
    name = models.CharField(max_length=100, verbose_name="氏名")
    is_active = models.BooleanField(default=True)
    is_admin = models.BooleanField(default=False)
    is_staff = models.BooleanField(default=False)

    objects = UserManager()

    USERNAME_FIELD = 'account_id'
    REQUIRED_FIELDS = ["name"]

    def has_perm(self, perm, obj=None):
        return self.is_admin

    def has_module_perms(self, app_label):
        return self.is_admin

    def __str__(self):
        return self.account_id
