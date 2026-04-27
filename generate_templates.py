import os

os.makedirs('employees/templates/employees', exist_ok=True)
os.makedirs('contracts/templates/contracts', exist_ok=True)
os.makedirs('leaves/templates/leaves', exist_ok=True)
os.makedirs('salaries/templates/salaries', exist_ok=True)
os.makedirs('tasks/templates/tasks', exist_ok=True)

# ─── helper ──────────────────────────────────────────────────────────────────
def w(path, content):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"  OK {path}")

# ═══════════════════════════════════════════════════════════════════════════
# EMPLOYEES
# ═══════════════════════════════════════════════════════════════════════════

w('employees/templates/employees/list.html', """
{% extends 'base.html' %}
{% block title %}Employes{% endblock %}
{% block page_title %}Gestion des Employes{% endblock %}
{% block nav_emp %}active{% endblock %}
{% block content %}
<div class="d-flex justify-content-between align-items-center mb-3">
  <h5 class="fw-bold mb-0">Liste des employes</h5>
  {% if user.can_manage %}
  <a href="{% url 'employees:create' %}" class="btn btn-primary">
    <i class="bi bi-person-plus-fill me-2"></i>Nouvel employe
  </a>
  {% endif %}
</div>
<div class="card border-0 shadow-sm rounded-4">
  <div class="card-body p-3">
    <form method="get" class="row g-2 mb-3">
      <div class="col-md-4">
        <input name="q" value="{{ q }}" class="form-control" placeholder="Rechercher...">
      </div>
      <div class="col-md-3">
        <select name="service" class="form-select">
          <option value="">Tous les services</option>
          {% for s in services %}
          <option value="{{ s.pk }}" {% if sel_service == s.pk|stringformat:"s" %}selected{% endif %}>{{ s.nom }}</option>
          {% endfor %}
        </select>
      </div>
      <div class="col-md-3">
        <select name="statut" class="form-select">
          <option value="">Tous les statuts</option>
          {% for v,l in statuts %}
          <option value="{{ v }}" {% if sel_statut == v %}selected{% endif %}>{{ l }}</option>
          {% endfor %}
        </select>
      </div>
      <div class="col-md-2">
        <button class="btn btn-outline-primary w-100"><i class="bi bi-search"></i> Filtrer</button>
      </div>
    </form>
    <div class="table-responsive">
      <table class="table table-hover align-middle mb-0">
        <thead>
          <tr>
            <th>Matricule</th><th>Nom complet</th><th>Service</th>
            <th>Poste</th><th>Statut</th><th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {% for emp in employes %}
          <tr>
            <td><span class="badge bg-secondary">{{ emp.matricule }}</span></td>
            <td>{{ emp.nom_complet }}</td>
            <td>{{ emp.service|default:"Non affecte" }}</td>
            <td>{{ emp.poste|default:"Non defini" }}</td>
            <td><span class="badge badge-{{ emp.statut }}">{{ emp.get_statut_display }}</span></td>
            <td>
              <a href="{% url 'employees:detail' emp.pk %}" class="btn btn-sm btn-outline-primary"><i class="bi bi-eye"></i></a>
              {% if user.can_manage %}
              <a href="{% url 'employees:edit' emp.pk %}" class="btn btn-sm btn-outline-secondary"><i class="bi bi-pencil"></i></a>
              <a href="{% url 'employees:delete' emp.pk %}" class="btn btn-sm btn-outline-danger"><i class="bi bi-trash"></i></a>
              {% endif %}
            </td>
          </tr>
          {% empty %}
          <tr><td colspan="6" class="text-center text-muted py-4">Aucun employe.</td></tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
  </div>
</div>
{% endblock %}
""")

w('employees/templates/employees/detail.html', """
{% extends 'base.html' %}
{% block title %}{{ emp }}{% endblock %}
{% block page_title %}Fiche Employe{% endblock %}
{% block nav_emp %}active{% endblock %}
{% block content %}
<div class="row g-3">
  <div class="col-lg-4">
    <div class="card border-0 shadow-sm rounded-4 text-center p-4">
      <div class="rounded-circle bg-primary text-white d-flex align-items-center justify-content-center mx-auto mb-3 fw-bold fs-2" style="width:90px;height:90px;">
        {{ emp.utilisateur.first_name|first }}{{ emp.utilisateur.last_name|first }}
      </div>
      <h5 class="fw-bold mb-1">{{ emp.nom_complet }}</h5>
      <span class="badge bg-secondary mb-2">{{ emp.matricule }}</span><br>
      <span class="badge badge-{{ emp.statut }}">{{ emp.get_statut_display }}</span>
      {% if user.can_manage %}
      <div class="mt-3 d-flex gap-2 justify-content-center">
        <a href="{% url 'employees:edit' emp.pk %}" class="btn btn-outline-primary btn-sm">Modifier</a>
        <a href="{% url 'employees:delete' emp.pk %}" class="btn btn-outline-danger btn-sm">Supprimer</a>
      </div>
      {% endif %}
    </div>
  </div>
  <div class="col-lg-8">
    <div class="card border-0 shadow-sm rounded-4 p-4 mb-3">
      <h6 class="fw-bold text-primary mb-3">Informations</h6>
      <div class="row g-2">
        <div class="col-6"><span class="text-muted small">Email</span><div class="fw-semibold">{{ emp.email }}</div></div>
        <div class="col-6"><span class="text-muted small">Telephone</span><div class="fw-semibold">{{ emp.utilisateur.telephone|default:"Non renseigne" }}</div></div>
        <div class="col-6"><span class="text-muted small">Date embauche</span><div class="fw-semibold">{{ emp.date_embauche }}</div></div>
        <div class="col-6"><span class="text-muted small">Service</span><div class="fw-semibold">{{ emp.service|default:"Non affecte" }}</div></div>
        <div class="col-6"><span class="text-muted small">Poste</span><div class="fw-semibold">{{ emp.poste|default:"Non defini" }}</div></div>
        <div class="col-6"><span class="text-muted small">Adresse</span><div class="fw-semibold">{{ emp.adresse|default:"Non renseignee" }}</div></div>
      </div>
    </div>
    <div class="row g-3">
      <div class="col-md-6">
        <div class="card border-0 shadow-sm rounded-4 p-3">
          <h6 class="fw-bold text-success mb-2">Contrats</h6>
          {% for c in emp.contrats.all %}
          <div class="small border-bottom py-1">{{ c.type_contrat }} <span class="badge badge-{{ c.statut }}">{{ c.get_statut_display }}</span></div>
          {% empty %}<p class="text-muted small">Aucun contrat.</p>{% endfor %}
        </div>
      </div>
      <div class="col-md-6">
        <div class="card border-0 shadow-sm rounded-4 p-3">
          <h6 class="fw-bold text-warning mb-2">Conges</h6>
          {% for cg in emp.conges.all|slice:":4" %}
          <div class="small border-bottom py-1">{{ cg.get_type_conge_display }} <span class="badge badge-{{ cg.statut }}">{{ cg.get_statut_display }}</span></div>
          {% empty %}<p class="text-muted small">Aucun conge.</p>{% endfor %}
        </div>
      </div>
    </div>
  </div>
</div>
{% endblock %}
""")

w('employees/templates/employees/form.html', """
{% extends 'base.html' %}
{% block title %}{{ titre }}{% endblock %}
{% block page_title %}{{ titre }}{% endblock %}
{% block nav_emp %}active{% endblock %}
{% block content %}
<div class="row justify-content-center">
  <div class="col-lg-8">
    <div class="card border-0 shadow-sm rounded-4 p-4">
      <h5 class="fw-bold mb-4 text-primary">{{ titre }}</h5>
      <form method="post">
        {% csrf_token %}
        {% if user_form %}
        <h6 class="fw-semibold text-muted mb-3 border-bottom pb-2">Compte utilisateur</h6>
        <div class="row g-3 mb-3">
          {% for field in user_form %}
          <div class="col-md-6">
            <label class="form-label fw-semibold small">{{ field.label }}</label>
            {{ field }}
            {% if field.errors %}<div class="text-danger small">{{ field.errors }}</div>{% endif %}
          </div>
          {% endfor %}
        </div>
        <h6 class="fw-semibold text-muted mb-3 border-bottom pb-2">Informations RH</h6>
        {% endif %}
        <div class="row g-3">
          {% for field in emp_form %}
          <div class="col-md-6">
            <label class="form-label fw-semibold small">{{ field.label }}</label>
            {{ field }}
            {% if field.errors %}<div class="text-danger small">{{ field.errors }}</div>{% endif %}
          </div>
          {% endfor %}
        </div>
        <div class="d-flex gap-2 mt-4">
          <button type="submit" class="btn btn-primary px-4"><i class="bi bi-save me-2"></i>Enregistrer</button>
          <a href="{% url 'employees:list' %}" class="btn btn-outline-secondary">Annuler</a>
        </div>
      </form>
    </div>
  </div>
</div>
{% endblock %}
""")

w('employees/templates/employees/confirm_delete.html', """
{% extends 'base.html' %}
{% block title %}Supprimer{% endblock %}
{% block page_title %}Supprimer un employe{% endblock %}
{% block content %}
<div class="row justify-content-center"><div class="col-md-5">
  <div class="card border-0 shadow-sm rounded-4 p-4 text-center">
    <i class="bi bi-exclamation-triangle-fill text-danger fs-1 mb-3"></i>
    <h5 class="fw-bold">Confirmer la suppression</h5>
    <p class="text-muted">Supprimer <strong>{{ emp }}</strong> ? Cette action est irreversible.</p>
    <form method="post" class="d-flex justify-content-center gap-2 mt-3">
      {% csrf_token %}
      <button type="submit" class="btn btn-danger px-4">Supprimer</button>
      <a href="{% url 'employees:list' %}" class="btn btn-outline-secondary">Annuler</a>
    </form>
  </div>
</div></div>
{% endblock %}
""")

w('employees/templates/employees/services.html', """
{% extends 'base.html' %}
{% block title %}Services{% endblock %}
{% block page_title %}Gestion des Services{% endblock %}
{% block nav_svc %}active{% endblock %}
{% block content %}
<div class="d-flex justify-content-between align-items-center mb-3">
  <h5 class="fw-bold mb-0">Services</h5>
  <a href="{% url 'employees:service_create' %}" class="btn btn-primary"><i class="bi bi-plus-circle me-2"></i>Nouveau service</a>
</div>
<div class="row g-3">
  {% for svc in services %}
  <div class="col-md-4">
    <div class="card border-0 shadow-sm rounded-4 p-3">
      <div class="d-flex justify-content-between align-items-center mb-2">
        <h6 class="fw-bold mb-0 text-primary"><i class="bi bi-diagram-3-fill me-2"></i>{{ svc.nom }}</h6>
        <a href="{% url 'employees:service_edit' svc.pk %}" class="btn btn-sm btn-outline-secondary"><i class="bi bi-pencil"></i></a>
      </div>
      <p class="text-muted small mb-2">{{ svc.description|default:"Aucune description." }}</p>
      <span class="badge bg-primary">{{ svc.employes.count }} employe(s)</span>
    </div>
  </div>
  {% empty %}
  <div class="col-12"><p class="text-muted text-center py-4">Aucun service cree.</p></div>
  {% endfor %}
</div>
{% endblock %}
""")

w('employees/templates/employees/service_form.html', """
{% extends 'base.html' %}
{% block title %}{{ titre }}{% endblock %}
{% block page_title %}{{ titre }}{% endblock %}
{% block nav_svc %}active{% endblock %}
{% block content %}
<div class="row justify-content-center"><div class="col-md-6">
  <div class="card border-0 shadow-sm rounded-4 p-4">
    <h5 class="fw-bold mb-4">{{ titre }}</h5>
    <form method="post">{% csrf_token %}
      {% for field in form %}
      <div class="mb-3">
        <label class="form-label fw-semibold small">{{ field.label }}</label>{{ field }}
        {% if field.errors %}<div class="text-danger small">{{ field.errors }}</div>{% endif %}
      </div>
      {% endfor %}
      <div class="d-flex gap-2 mt-3">
        <button type="submit" class="btn btn-primary px-4"><i class="bi bi-save me-2"></i>Enregistrer</button>
        <a href="{% url 'employees:services' %}" class="btn btn-outline-secondary">Annuler</a>
      </div>
    </form>
  </div>
</div></div>
{% endblock %}
""")

# ═══════════════════════════════════════════════════════════════════════════
# CONTRACTS
# ═══════════════════════════════════════════════════════════════════════════

w('contracts/templates/contracts/list.html', """
{% extends 'base.html' %}
{% block title %}Contrats{% endblock %}
{% block page_title %}Gestion des Contrats{% endblock %}
{% block nav_ctr %}active{% endblock %}
{% block content %}
<div class="d-flex justify-content-between align-items-center mb-3">
  <h5 class="fw-bold mb-0">Contrats</h5>
  {% if user.can_manage %}
  <a href="{% url 'contracts:create' %}" class="btn btn-primary"><i class="bi bi-plus-circle me-2"></i>Nouveau contrat</a>
  {% endif %}
</div>
<div class="card border-0 shadow-sm rounded-4">
  <div class="card-body p-3">
    <form method="get" class="row g-2 mb-3">
      <div class="col-md-4">
        <select name="statut" class="form-select">
          <option value="">Tous les statuts</option>
          {% for v,l in statuts %}<option value="{{ v }}" {% if sel_statut == v %}selected{% endif %}>{{ l }}</option>{% endfor %}
        </select>
      </div>
      <div class="col-md-2">
        <button class="btn btn-outline-primary w-100"><i class="bi bi-search"></i> Filtrer</button>
      </div>
    </form>
    <div class="table-responsive">
      <table class="table table-hover align-middle mb-0">
        <thead>
          <tr><th>Numero</th><th>Employe</th><th>Type</th><th>Debut</th><th>Fin</th><th>Salaire brut</th><th>Statut</th><th>Actions</th></tr>
        </thead>
        <tbody>
          {% for c in contrats %}
          <tr>
            <td><code>{{ c.numero }}</code></td>
            <td>{{ c.employe.nom_complet }}</td>
            <td><span class="badge bg-info text-dark">{{ c.type_contrat }}</span></td>
            <td>{{ c.date_debut }}</td>
            <td>{{ c.date_fin|default:"Indeterminee" }}</td>
            <td class="fw-semibold">{{ c.salaire_brut }} MAD</td>
            <td><span class="badge badge-{{ c.statut }}">{{ c.get_statut_display }}</span></td>
            <td>
              <a href="{% url 'contracts:detail' c.pk %}" class="btn btn-sm btn-outline-primary"><i class="bi bi-eye"></i></a>
              {% if user.can_manage %}
              <a href="{% url 'contracts:edit' c.pk %}" class="btn btn-sm btn-outline-secondary"><i class="bi bi-pencil"></i></a>
              {% endif %}
            </td>
          </tr>
          {% empty %}
          <tr><td colspan="8" class="text-center text-muted py-4">Aucun contrat.</td></tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
  </div>
</div>
{% endblock %}
""")

w('contracts/templates/contracts/detail.html', """
{% extends 'base.html' %}
{% block title %}Contrat {{ c.numero }}{% endblock %}
{% block page_title %}Detail du Contrat{% endblock %}
{% block nav_ctr %}active{% endblock %}
{% block content %}
<div class="row justify-content-center">
  <div class="col-lg-7">
    <div class="card border-0 shadow-sm rounded-4 p-4">
      <div class="d-flex justify-content-between align-items-start mb-4">
        <div>
          <h5 class="fw-bold mb-1">Contrat <code>{{ c.numero }}</code></h5>
          <span class="badge badge-{{ c.statut }} me-2">{{ c.get_statut_display }}</span>
          <span class="badge bg-info text-dark">{{ c.type_contrat }}</span>
        </div>
        {% if user.can_manage %}
        <a href="{% url 'contracts:edit' c.pk %}" class="btn btn-outline-primary btn-sm"><i class="bi bi-pencil me-1"></i>Modifier</a>
        {% endif %}
      </div>
      <div class="row g-3 mb-4">
        <div class="col-6"><span class="text-muted small">Employe</span><div class="fw-semibold">{{ c.employe.nom_complet }}</div></div>
        <div class="col-6"><span class="text-muted small">Salaire brut</span><div class="fw-semibold text-success">{{ c.salaire_brut }} MAD</div></div>
        <div class="col-6"><span class="text-muted small">Date debut</span><div class="fw-semibold">{{ c.date_debut }}</div></div>
        <div class="col-6"><span class="text-muted small">Date fin</span><div class="fw-semibold">{{ c.date_fin|default:"Indeterminee (CDI)" }}</div></div>
      </div>
      {% if c.description %}
      <div class="alert alert-light border">{{ c.description }}</div>
      {% endif %}
      {% if user.can_manage %}
      <div class="border-top pt-3">
        <h6 class="fw-semibold mb-2">Changer le statut</h6>
        <div class="d-flex flex-wrap gap-2">
          <a href="{% url 'contracts:changer_statut' c.pk 'ACTIF' %}" class="btn btn-sm btn-success">Activer</a>
          <a href="{% url 'contracts:changer_statut' c.pk 'SUSPENDU' %}" class="btn btn-sm btn-warning">Suspendre</a>
          <a href="{% url 'contracts:changer_statut' c.pk 'RESILIE' %}" class="btn btn-sm btn-danger">Resilier</a>
          <a href="{% url 'contracts:changer_statut' c.pk 'ARCHIVE' %}" class="btn btn-sm btn-secondary">Archiver</a>
        </div>
      </div>
      {% endif %}
    </div>
  </div>
</div>
{% endblock %}
""")

w('contracts/templates/contracts/form.html', """
{% extends 'base.html' %}
{% block title %}{{ titre }}{% endblock %}
{% block page_title %}{{ titre }}{% endblock %}
{% block nav_ctr %}active{% endblock %}
{% block content %}
<div class="row justify-content-center"><div class="col-lg-7">
  <div class="card border-0 shadow-sm rounded-4 p-4">
    <h5 class="fw-bold mb-4 text-primary">{{ titre }}</h5>
    <form method="post">{% csrf_token %}
      <div class="row g-3">
        {% for field in form %}
        <div class="col-md-6">
          <label class="form-label fw-semibold small">{{ field.label }}</label>
          {{ field }}
          {% if field.errors %}<div class="text-danger small">{{ field.errors }}</div>{% endif %}
        </div>
        {% endfor %}
      </div>
      <div class="d-flex gap-2 mt-4">
        <button type="submit" class="btn btn-primary px-4"><i class="bi bi-save me-2"></i>Enregistrer</button>
        <a href="{% url 'contracts:list' %}" class="btn btn-outline-secondary">Annuler</a>
      </div>
    </form>
  </div>
</div></div>
{% endblock %}
""")

# ═══════════════════════════════════════════════════════════════════════════
# LEAVES
# ═══════════════════════════════════════════════════════════════════════════

w('leaves/templates/leaves/list.html', """
{% extends 'base.html' %}
{% block title %}Conges{% endblock %}
{% block page_title %}Gestion des Conges{% endblock %}
{% block nav_lv %}active{% endblock %}
{% block content %}
<div class="d-flex justify-content-between align-items-center mb-3">
  <h5 class="fw-bold mb-0">Demandes de conge</h5>
  {% if not user.can_manage %}
  <a href="{% url 'leaves:create' %}" class="btn btn-primary"><i class="bi bi-plus-circle me-2"></i>Nouvelle demande</a>
  {% endif %}
</div>
<div class="card border-0 shadow-sm rounded-4">
  <div class="card-body p-3">
    <form method="get" class="row g-2 mb-3">
      <div class="col-md-4">
        <select name="statut" class="form-select">
          <option value="">Tous les statuts</option>
          {% for v,l in statuts %}<option value="{{ v }}" {% if sel_statut == v %}selected{% endif %}>{{ l }}</option>{% endfor %}
        </select>
      </div>
      <div class="col-md-2">
        <button class="btn btn-outline-primary w-100"><i class="bi bi-search"></i> Filtrer</button>
      </div>
    </form>
    <div class="table-responsive">
      <table class="table table-hover align-middle mb-0">
        <thead>
          <tr>
            {% if user.can_manage %}<th>Employe</th>{% endif %}
            <th>Type</th><th>Debut</th><th>Fin</th><th>Jours</th><th>Statut</th><th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {% for c in conges %}
          <tr>
            {% if user.can_manage %}<td>{{ c.employe.nom_complet }}</td>{% endif %}
            <td>{{ c.get_type_conge_display }}</td>
            <td>{{ c.date_debut }}</td>
            <td>{{ c.date_fin }}</td>
            <td><span class="badge bg-primary">{{ c.nb_jours }}j</span></td>
            <td><span class="badge badge-{{ c.statut }}">{{ c.get_statut_display }}</span></td>
            <td>
              <a href="{% url 'leaves:detail' c.pk %}" class="btn btn-sm btn-outline-primary"><i class="bi bi-eye"></i></a>
              {% if user.can_manage and c.statut == 'SOUMISE' %}
              <a href="{% url 'leaves:approuver' c.pk %}" class="btn btn-sm btn-success" title="Approuver"><i class="bi bi-check-lg"></i></a>
              {% endif %}
            </td>
          </tr>
          {% empty %}
          <tr><td colspan="7" class="text-center text-muted py-4">Aucune demande.</td></tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
  </div>
</div>
{% endblock %}
""")

w('leaves/templates/leaves/form.html', """
{% extends 'base.html' %}
{% block title %}{{ titre }}{% endblock %}
{% block page_title %}{{ titre }}{% endblock %}
{% block nav_lv %}active{% endblock %}
{% block content %}
<div class="row justify-content-center"><div class="col-lg-6">
  <div class="card border-0 shadow-sm rounded-4 p-4">
    <h5 class="fw-bold mb-4 text-primary">{{ titre }}</h5>
    <form method="post">{% csrf_token %}
      {% for field in form %}
      <div class="mb-3">
        <label class="form-label fw-semibold small">{{ field.label }}</label>{{ field }}
        {% if field.errors %}<div class="text-danger small">{{ field.errors }}</div>{% endif %}
      </div>
      {% endfor %}
      <div class="d-flex gap-2 mt-3">
        <button type="submit" class="btn btn-primary px-4"><i class="bi bi-send me-2"></i>Soumettre</button>
        <a href="{% url 'leaves:list' %}" class="btn btn-outline-secondary">Annuler</a>
      </div>
    </form>
  </div>
</div></div>
{% endblock %}
""")

w('leaves/templates/leaves/detail.html', """
{% extends 'base.html' %}
{% block title %}Demande de conge{% endblock %}
{% block page_title %}Detail de la Demande{% endblock %}
{% block nav_lv %}active{% endblock %}
{% block content %}
<div class="row justify-content-center"><div class="col-lg-7">
  <div class="card border-0 shadow-sm rounded-4 p-4">
    <div class="d-flex justify-content-between align-items-start mb-4">
      <div>
        <h5 class="fw-bold mb-1">{{ c.get_type_conge_display }}</h5>
        <span class="badge badge-{{ c.statut }}">{{ c.get_statut_display }}</span>
      </div>
      <span class="badge bg-primary fs-6">{{ c.nb_jours }} jour(s)</span>
    </div>
    <div class="row g-3 mb-4">
      <div class="col-6"><span class="text-muted small">Employe</span><div class="fw-semibold">{{ c.employe.nom_complet }}</div></div>
      <div class="col-6"><span class="text-muted small">Date debut</span><div class="fw-semibold">{{ c.date_debut }}</div></div>
      <div class="col-6"><span class="text-muted small">Date fin</span><div class="fw-semibold">{{ c.date_fin }}</div></div>
      <div class="col-6"><span class="text-muted small">Soumis le</span><div class="fw-semibold">{{ c.created_at|date:"d/m/Y" }}</div></div>
    </div>
    {% if c.motif %}
    <div class="mb-3">
      <span class="text-muted small">Motif</span>
      <div class="alert alert-light border mt-1">{{ c.motif }}</div>
    </div>
    {% endif %}
    {% if c.motif_refus %}
    <div class="alert alert-danger"><strong>Motif du refus :</strong> {{ c.motif_refus }}</div>
    {% endif %}
    {% if c.valide_par %}
    <p class="text-muted small">Traite par : <strong>{{ c.valide_par.get_full_name }}</strong></p>
    {% endif %}
    <div class="d-flex flex-wrap gap-2 border-top pt-3">
      {% if user.can_manage and c.statut == 'SOUMISE' %}
      <a href="{% url 'leaves:approuver' c.pk %}" class="btn btn-success"><i class="bi bi-check-lg me-2"></i>Approuver</a>
      <button class="btn btn-danger" data-bs-toggle="collapse" data-bs-target="#refusForm">
        <i class="bi bi-x-lg me-2"></i>Refuser
      </button>
      {% endif %}
      {% if c.statut in 'SOUMISE APPROUVEE' %}
      <form method="post" action="{% url 'leaves:annuler' c.pk %}">{% csrf_token %}
        <button class="btn btn-outline-secondary">Annuler la demande</button>
      </form>
      {% endif %}
      <a href="{% url 'leaves:list' %}" class="btn btn-outline-primary">Retour</a>
    </div>
    {% if user.can_manage and c.statut == 'SOUMISE' %}
    <div class="collapse mt-3" id="refusForm">
      <div class="card card-body border-danger">
        <form method="post" action="{% url 'leaves:refuser' c.pk %}">{% csrf_token %}
          <div class="mb-3">
            <label class="form-label fw-semibold">Motif du refus *</label>
            {{ refus_form.motif_refus }}
          </div>
          <button type="submit" class="btn btn-danger">Confirmer le refus</button>
        </form>
      </div>
    </div>
    {% endif %}
  </div>
</div></div>
{% endblock %}
""")

# ═══════════════════════════════════════════════════════════════════════════
# SALARIES
# ═══════════════════════════════════════════════════════════════════════════

w('salaries/templates/salaries/list.html', """
{% extends 'base.html' %}
{% block title %}Salaires{% endblock %}
{% block page_title %}Gestion des Salaires{% endblock %}
{% block nav_sal %}active{% endblock %}
{% block content %}
<div class="d-flex justify-content-between align-items-center mb-3">
  <h5 class="fw-bold mb-0">Salaires</h5>
  {% if user.can_manage %}
  <div class="d-flex gap-2">
    <button class="btn btn-outline-primary" data-bs-toggle="modal" data-bs-target="#calcModal">
      <i class="bi bi-calculator me-2"></i>Calcul automatique
    </button>
    <a href="{% url 'salaries:create' %}" class="btn btn-primary"><i class="bi bi-plus-circle me-2"></i>Saisir un salaire</a>
  </div>
  {% endif %}
</div>
<div class="alert alert-success border-0 shadow-sm rounded-4 d-flex justify-content-between align-items-center">
  <span><i class="bi bi-cash-coin me-2"></i>Masse salariale filtrée</span>
  <strong class="fs-5">{{ total_net|floatformat:2 }} MAD</strong>
</div>
<div class="card border-0 shadow-sm rounded-4">
  <div class="card-body p-3">
    <form method="get" class="row g-2 mb-3">
      <div class="col-md-3">
        <input name="mois" type="number" value="{{ sel_mois }}" class="form-control" placeholder="Mois (1-12)" min="1" max="12">
      </div>
      <div class="col-md-3">
        <input name="annee" type="number" value="{{ sel_annee }}" class="form-control" placeholder="Annee">
      </div>
      <div class="col-md-2">
        <button class="btn btn-outline-primary w-100"><i class="bi bi-search"></i> Filtrer</button>
      </div>
    </form>
    <div class="table-responsive">
      <table class="table table-hover align-middle mb-0">
        <thead>
          <tr><th>Employe</th><th>Periode</th><th>Brut</th><th>Primes</th><th>Deductions</th><th class="text-success">Net</th><th>Actions</th></tr>
        </thead>
        <tbody>
          {% for s in salaires %}
          <tr>
            <td>{{ s.employe.nom_complet }}</td>
            <td><span class="badge bg-secondary">{{ s.mois|stringformat:"02d" }}/{{ s.annee }}</span></td>
            <td>{{ s.salaire_brut }}</td>
            <td class="text-success">+{{ s.primes }}</td>
            <td class="text-danger">-{{ s.deductions }}</td>
            <td class="fw-bold text-success">{{ s.salaire_net }} MAD</td>
            <td>
              {% if user.can_manage %}
              <a href="{% url 'salaries:edit' s.pk %}" class="btn btn-sm btn-outline-secondary"><i class="bi bi-pencil"></i></a>
              {% endif %}
            </td>
          </tr>
          {% empty %}
          <tr><td colspan="7" class="text-center text-muted py-4">Aucun salaire.</td></tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
  </div>
</div>

{% if user.can_manage %}
<div class="modal fade" id="calcModal" tabindex="-1">
  <div class="modal-dialog modal-dialog-centered">
    <div class="modal-content rounded-4 border-0">
      <div class="modal-header border-0">
        <h5 class="modal-title fw-bold"><i class="bi bi-calculator me-2 text-primary"></i>Calcul automatique</h5>
        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
      </div>
      <div class="modal-body">
        <form method="post" action="{% url 'salaries:calcul' %}">{% csrf_token %}
          <div class="row g-3">
            <div class="col-6">
              <label class="form-label fw-semibold small">Mois</label>
              <input type="number" name="mois" class="form-control" min="1" max="12" required>
            </div>
            <div class="col-6">
              <label class="form-label fw-semibold small">Annee</label>
              <input type="number" name="annee" class="form-control" min="2020" required>
            </div>
          </div>
          <div class="alert alert-info mt-3 small">
            Genere automatiquement les salaires nets pour tous les employes actifs en fonction de leur grille de poste.
          </div>
          <button type="submit" class="btn btn-primary w-100 mt-2">Lancer le calcul</button>
        </form>
      </div>
    </div>
  </div>
</div>
{% endif %}
{% endblock %}
""")

w('salaries/templates/salaries/form.html', """
{% extends 'base.html' %}
{% block title %}{{ titre }}{% endblock %}
{% block page_title %}{{ titre }}{% endblock %}
{% block nav_sal %}active{% endblock %}
{% block content %}
<div class="row justify-content-center"><div class="col-lg-6">
  <div class="card border-0 shadow-sm rounded-4 p-4">
    <h5 class="fw-bold mb-4 text-primary">{{ titre }}</h5>
    <form method="post">{% csrf_token %}
      <div class="row g-3">
        {% for field in form %}
        <div class="col-md-6">
          <label class="form-label fw-semibold small">{{ field.label }}</label>{{ field }}
          {% if field.errors %}<div class="text-danger small">{{ field.errors }}</div>{% endif %}
        </div>
        {% endfor %}
      </div>
      <div class="d-flex gap-2 mt-4">
        <button type="submit" class="btn btn-primary px-4"><i class="bi bi-save me-2"></i>Enregistrer</button>
        <a href="{% url 'salaries:list' %}" class="btn btn-outline-secondary">Annuler</a>
      </div>
    </form>
  </div>
</div></div>
{% endblock %}
""")

# ═══════════════════════════════════════════════════════════════════════════
# TASKS
# ═══════════════════════════════════════════════════════════════════════════

w('tasks/templates/tasks/list.html', """
{% extends 'base.html' %}
{% block title %}Taches{% endblock %}
{% block page_title %}Gestion des Taches{% endblock %}
{% block nav_tsk %}active{% endblock %}
{% block content %}
<div class="d-flex justify-content-between align-items-center mb-3">
  <h5 class="fw-bold mb-0">Taches</h5>
  {% if user.can_manage %}
  <a href="{% url 'tasks:create' %}" class="btn btn-primary"><i class="bi bi-plus-circle me-2"></i>Nouvelle tache</a>
  {% endif %}
</div>
<div class="card border-0 shadow-sm rounded-4">
  <div class="card-body p-3">
    <form method="get" class="row g-2 mb-3">
      <div class="col-md-4">
        <select name="statut" class="form-select">
          <option value="">Tous les statuts</option>
          {% for v,l in statuts %}<option value="{{ v }}" {% if sel_statut == v %}selected{% endif %}>{{ l }}</option>{% endfor %}
        </select>
      </div>
      <div class="col-md-2">
        <button class="btn btn-outline-primary w-100"><i class="bi bi-search"></i> Filtrer</button>
      </div>
    </form>
    <div class="table-responsive">
      <table class="table table-hover align-middle mb-0">
        <thead>
          <tr><th>Titre</th><th>Assigne a</th><th>Priorite</th><th>Echeance</th><th>Statut</th><th>Actions</th></tr>
        </thead>
        <tbody>
          {% for t in taches %}
          <tr>
            <td class="fw-semibold">{{ t.titre }}</td>
            <td>{{ t.assigne_a.nom_complet|default:"Non assigne" }}</td>
            <td>
              <span class="badge {% if t.priorite == 'URGENTE' %}bg-danger{% elif t.priorite == 'HAUTE' %}bg-warning text-dark{% elif t.priorite == 'NORMALE' %}bg-info text-dark{% else %}bg-secondary{% endif %}">
                {{ t.get_priorite_display }}
              </span>
            </td>
            <td>{{ t.date_echeance|default:"—" }}</td>
            <td><span class="badge badge-{{ t.statut }}">{{ t.get_statut_display }}</span></td>
            <td>
              {% if user.can_manage %}
              <a href="{% url 'tasks:edit' t.pk %}" class="btn btn-sm btn-outline-secondary"><i class="bi bi-pencil"></i></a>
              {% endif %}
              {% if t.statut == 'EN_COURS' %}
              <a href="{% url 'tasks:changer_statut' t.pk 'TERMINEE' %}" class="btn btn-sm btn-success" title="Terminer"><i class="bi bi-check-lg"></i></a>
              {% elif t.statut == 'ASSIGNEE' %}
              <a href="{% url 'tasks:changer_statut' t.pk 'EN_COURS' %}" class="btn btn-sm btn-primary" title="Demarrer"><i class="bi bi-play-fill"></i></a>
              {% endif %}
            </td>
          </tr>
          {% empty %}
          <tr><td colspan="6" class="text-center text-muted py-4">Aucune tache.</td></tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
  </div>
</div>
{% endblock %}
""")

w('tasks/templates/tasks/form.html', """
{% extends 'base.html' %}
{% block title %}{{ titre }}{% endblock %}
{% block page_title %}{{ titre }}{% endblock %}
{% block nav_tsk %}active{% endblock %}
{% block content %}
<div class="row justify-content-center"><div class="col-lg-6">
  <div class="card border-0 shadow-sm rounded-4 p-4">
    <h5 class="fw-bold mb-4 text-primary">{{ titre }}</h5>
    <form method="post">{% csrf_token %}
      {% for field in form %}
      <div class="mb-3">
        <label class="form-label fw-semibold small">{{ field.label }}</label>{{ field }}
        {% if field.errors %}<div class="text-danger small">{{ field.errors }}</div>{% endif %}
      </div>
      {% endfor %}
      <div class="d-flex gap-2 mt-3">
        <button type="submit" class="btn btn-primary px-4"><i class="bi bi-save me-2"></i>Enregistrer</button>
        <a href="{% url 'tasks:list' %}" class="btn btn-outline-secondary">Annuler</a>
      </div>
    </form>
  </div>
</div></div>
{% endblock %}
""")

print("ALL templates generated successfully!")
