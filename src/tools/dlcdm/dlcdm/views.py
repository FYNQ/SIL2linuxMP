from django.shortcuts import redirect

def redirect_root(request):
        return redirect('dlcdm_project_list')
