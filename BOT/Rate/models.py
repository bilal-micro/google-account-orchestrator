from django.db import models
# Create your models here.

class Rate(models.Model):
    Link = models.URLField()
    Number_traffic = models.IntegerField()
    number_stars = models.IntegerField(default = 4)
    category = models.ForeignKey("Category" , on_delete = models.CASCADE)
    #Content = models.CharField(max_length = 100)
    #isActivate = models.BooleanField()

class RateLog(models.Model):
    rate = models.ForeignKey(Rate , on_delete = models.CASCADE)
    content = models.CharField(max_length = 1000)



class Content(models.Model):
    content = models.CharField(max_length= 200)
    category = models.ForeignKey('Category' , on_delete = models.CASCADE)


class Category(models.Model):
    name = models.CharField(max_length = 100)
    def __str__(self) -> str:
        return self.name