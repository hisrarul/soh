# Usage:
#   make render ENV=us-east-1-prod          # render templates to rendered/<ENV>/
#   make create ENV=us-east-1-prod          # render + upsert kops specs + preview
#   make apply  ENV=us-east-1-prod          # render + kops update --yes
#   make validate ENV=us-east-1-prod        # validate cluster health
#   make rolling-update ENV=us-east-1-prod  # rolling update after IG changes
#   make delete-preview ENV=us-east-1-prod  # preview cluster deletion
#   make delete ENV=us-east-1-prod          # delete cluster resources

TEMPLATES_DIR := templates
VALUES_DIR    := values
RENDERED_DIR  := rendered

# Derive cluster name and state store from the values file (used by kops commands)
CLUSTER_NAME  = $(shell grep '^clusterName:' $(VALUES_DIR)/$(ENV).yaml | awk '{print $$2}')
STATE_STORE   = $(shell grep '^stateStore:' $(VALUES_DIR)/$(ENV).yaml | awk '{print $$2}' | tr -d '"')

# Export so kops picks it up automatically in all targets
export KOPS_STATE_STORE = $(STATE_STORE)

.PHONY: render create apply validate rolling-update delete-preview delete clean help

help:
	@echo ""
	@echo "  make render          ENV=<env>   Render templates into rendered/<env>/"
	@echo "  make create          ENV=<env>   Render + upsert kops specs + preview"
	@echo "  make apply           ENV=<env>   Render + kops update cluster --yes"
	@echo "  make validate        ENV=<env>   kops validate cluster"
	@echo "  make rolling-update  ENV=<env>   kops rolling-update cluster --yes"
	@echo "  make delete-preview  ENV=<env>   Preview cluster deletion"
	@echo "  make delete          ENV=<env>   Delete cluster resources"
	@echo "  make clean           ENV=<env>   Remove rendered/<env>/ directory"
	@echo ""
	@echo "  Available environments:"
	@ls $(VALUES_DIR)/*.yaml 2>/dev/null | xargs -n1 basename | sed 's/\.yaml//' | sed 's/^/    /'
	@echo ""

## Render
render: _check-env
	@mkdir -p $(RENDERED_DIR)/$(ENV)
	@for tmpl in $(TEMPLATES_DIR)/*.tmpl; do \
	  out="$(RENDERED_DIR)/$(ENV)/$$(basename $${tmpl%.tmpl})"; \
	  echo "  rendering $$tmpl -> $$out"; \
	  kops toolbox template \
	    --name $(CLUSTER_NAME) \
	    --template "$$tmpl" \
	    --values $(VALUES_DIR)/$(ENV).yaml \
	    --out "$$out"; \
	done
	@echo "Rendered to $(RENDERED_DIR)/$(ENV)/"

## Create / preview
create: render
	@echo "==> kops replace --force (upsert objects into state store)"
	kops replace -f $(RENDERED_DIR)/$(ENV)/cluster.yaml --force
	kops replace -f $(RENDERED_DIR)/$(ENV)/ig-masters.yaml --force
	kops replace -f $(RENDERED_DIR)/$(ENV)/ig-nodes-ondemand.yaml --force
	kops replace -f $(RENDERED_DIR)/$(ENV)/ig-nodes-spot.yaml --force
	kops replace -f $(RENDERED_DIR)/$(ENV)/ig-nodes-mixed.yaml --force
	@echo ""
	@echo "==> Preview of changes:"
	kops update cluster $(CLUSTER_NAME)
	@echo ""
	@echo "Run 'make apply ENV=$(ENV)' to apply."

SSH_KEY_PATH  ?= $(HOME)/.ssh/k8s-prod.pub

## Apply
apply: render
	@echo "==> kops update cluster --yes  [CLUSTER: $(CLUSTER_NAME)]"
	kops replace -f $(RENDERED_DIR)/$(ENV)/cluster.yaml --force
	kops replace -f $(RENDERED_DIR)/$(ENV)/ig-masters.yaml --force
	kops replace -f $(RENDERED_DIR)/$(ENV)/ig-nodes-ondemand.yaml --force
	kops replace -f $(RENDERED_DIR)/$(ENV)/ig-nodes-spot.yaml --force
	kops replace -f $(RENDERED_DIR)/$(ENV)/ig-nodes-mixed.yaml --force
	@if [ -f "$(SSH_KEY_PATH)" ]; then \
	  echo "==> Registering SSH public key: $(SSH_KEY_PATH)"; \
	  kops create secret sshpublickey admin --name $(CLUSTER_NAME) -i $(SSH_KEY_PATH) 2>/dev/null || true; \
	else \
	  echo "WARNING: $(SSH_KEY_PATH) not found. Run: ssh-keygen -t ed25519 -f ~/.ssh/k8s-prod -N ''"; \
	fi
	kops update cluster $(CLUSTER_NAME) --yes --admin

## Validate
validate: _check-env
	kops validate cluster $(CLUSTER_NAME) --wait 10m

## Rolling update (after IG changes)
rolling-update: render
	kops replace -f $(RENDERED_DIR)/$(ENV)/cluster.yaml
	kops replace -f $(RENDERED_DIR)/$(ENV)/ig-masters.yaml
	kops replace -f $(RENDERED_DIR)/$(ENV)/ig-nodes-ondemand.yaml
	kops replace -f $(RENDERED_DIR)/$(ENV)/ig-nodes-spot.yaml
	kops replace -f $(RENDERED_DIR)/$(ENV)/ig-nodes-mixed.yaml
	kops update cluster $(CLUSTER_NAME) --yes
	kops rolling-update cluster $(CLUSTER_NAME) --yes

## Clean rendered output
clean: _check-env
	rm -rf $(RENDERED_DIR)/$(ENV)
	@echo "Removed $(RENDERED_DIR)/$(ENV)/"

## Delete cluster
delete-preview: _check-env
	kops delete cluster $(CLUSTER_NAME)

delete: _check-env
	kops delete cluster $(CLUSTER_NAME) --yes

## Internal guard
_check-env:
ifndef ENV
	$(error ENV is required. Usage: make <target> ENV=us-east-1-prod)
endif
	@test -f $(VALUES_DIR)/$(ENV).yaml || \
	  (echo "ERROR: $(VALUES_DIR)/$(ENV).yaml not found" && exit 1)
