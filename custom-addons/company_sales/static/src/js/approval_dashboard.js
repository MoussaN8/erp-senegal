
/** @odoo-module **/

import { Component, onWillStart, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { ListController } from "@web/views/list/list_controller";
import { listView } from "@web/views/list/list_view";
import { rpc } from "@web/core/network/rpc";

/* Composant des statistiques */
export class ApprovalDashboard extends Component {
    static template = "company_sales.ApprovalDashboard";

    setup() {
        this.orm = useService("orm");

        this.state = useState({
            pendingCount: 0,
            pendingAmount: 0,
            loading: true,
        });

        onWillStart(async () => {
            await this.loadStats();
        });
    }

    async loadStats() {
        try {
            const stats = await rpc(
            "/web/dataset/call_kw/sale.order/get_approval_dashboard_stats",
                {
                    model: "sale.order",
                    method: "get_approval_dashboard_stats",
                    args: [],
                    kwargs: {},
                }
);

            this.state.pendingCount = stats.pending_count;
            this.state.pendingAmount = stats.pending_amount;
        } finally {
            this.state.loading = false;
        }
    }

    get formattedAmount() {
        return new Intl.NumberFormat("fr-FR", {
            maximumFractionDigits: 0,
        }).format(this.state.pendingAmount);
    }
}


/* Contrôleur personnalisé de la liste */
export class ApprovalListController extends ListController {
    static template = "company_sales.ApprovalListView";

    static components = {
        ...ListController.components,
        ApprovalDashboard,
    };
}


/* Enregistrement de notre vue personnalisée */
registry.category("views").add("approval_tracking_list", {
    ...listView,
    Controller: ApprovalListController,
});
