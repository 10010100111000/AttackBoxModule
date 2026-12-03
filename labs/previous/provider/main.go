package main

import (
	"context"
	"os"
	"path/filepath"

	"github.com/hashicorp/terraform-plugin-sdk/v2/diag"
	"github.com/hashicorp/terraform-plugin-sdk/v2/helper/schema"
	"github.com/hashicorp/terraform-plugin-sdk/v2/plugin"
)

const examplesDirectory = "/home/jeremy/docker/previous/public/examples"

func main() {
	plugin.Serve(&plugin.ServeOpts{ProviderFunc: provider})
}

func provider() *schema.Provider {
	return &schema.Provider{
		ResourcesMap: map[string]*schema.Resource{
			"examples_example": exampleResource(),
		},
	}
}

func exampleResource() *schema.Resource {
	return &schema.Resource{
		CreateContext: createExample,
		ReadContext:   readExample,
		DeleteContext: deleteExample,
		Schema: map[string]*schema.Schema{
			"source_path": {
				Type:     schema.TypeString,
				Required: true,
				ForceNew: true,
			},
			"destination_path": {
				Type:     schema.TypeString,
				Computed: true,
			},
		},
	}
}

func createExample(ctx context.Context, data *schema.ResourceData, meta interface{}) diag.Diagnostics {
	source := data.Get("source_path").(string)
	contents, err := os.ReadFile(source)
	if err != nil {
		return diag.FromErr(err)
	}

	destination := filepath.Join(examplesDirectory, filepath.Base(source))
	if err := os.MkdirAll(examplesDirectory, 0755); err != nil {
		return diag.FromErr(err)
	}
	if err := os.WriteFile(destination, contents, 0644); err != nil {
		return diag.FromErr(err)
	}
	if err := os.Chown(destination, 0, 0); err != nil {
		return diag.FromErr(err)
	}
	if err := data.Set("destination_path", destination); err != nil {
		return diag.FromErr(err)
	}
	data.SetId(destination)
	return nil
}

func readExample(ctx context.Context, data *schema.ResourceData, meta interface{}) diag.Diagnostics {
	if _, err := os.Stat(data.Id()); err != nil {
		if os.IsNotExist(err) {
			data.SetId("")
			return nil
		}
		return diag.FromErr(err)
	}
	if err := data.Set("destination_path", data.Id()); err != nil {
		return diag.FromErr(err)
	}
	return nil
}

func deleteExample(ctx context.Context, data *schema.ResourceData, meta interface{}) diag.Diagnostics {
	if err := os.Remove(data.Id()); err != nil && !os.IsNotExist(err) {
		return diag.FromErr(err)
	}
	data.SetId("")
	return nil
}
