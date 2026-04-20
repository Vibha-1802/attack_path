import { Component, OnInit, OnDestroy, inject, ElementRef, NgZone, ChangeDetectorRef, PLATFORM_ID } from '@angular/core';
import { CommonModule, isPlatformBrowser } from '@angular/common';
import { RouterModule, Router, ActivatedRoute, NavigationEnd } from '@angular/router';
import { filter } from 'rxjs/operators';
import { Subscription } from 'rxjs';
import cytoscape from 'cytoscape';
import { GraphService } from '../../../core/services/graph.service';
import { ChatbotComponent } from '../../../shared/components/chatbot/chatbot.component';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule, RouterModule, ChatbotComponent],
  templateUrl: './dashboard.html'
})
export class DashboardComponent implements OnInit, OnDestroy {
  private graphService = inject(GraphService);
  private ngZone = inject(NgZone);
  private cdr = inject(ChangeDetectorRef);
  private platformId = inject(PLATFORM_ID);
  private router = inject(Router);
  private route = inject(ActivatedRoute);
  private cy: cytoscape.Core | undefined;
  private routerSubscription: Subscription | undefined;

  isLoading = true;
  selectedNode: any = null;
  selectedEdge: any = null;
  totalNodes = 0;
  totalEdges = 0;
  currentMode: 'full' | 'shortest-paths' | 'longest-paths' | 'vulnerability-paths' | 'schema' = 'full';

  // Data Storage based on Neo4j structure
  private nodeMap: Map<string, any> = new Map();

  // Dynamic Label Coloring
  private colorPalette = [
    '#8b5cf6', '#10b981', '#f59e0b', '#3b82f6', '#ef4444',
    '#ec4899', '#14b8a6', '#f97316', '#84cc16', '#06b6d4', '#a855f7'
  ];
  private labelColorMap = new Map<string, string>();

  ngOnInit() {
    // Check initial route
    this.checkRouteAndFetch();

    // Listen for route changes
    this.routerSubscription = this.router.events.pipe(
      filter(event => event instanceof NavigationEnd)
    ).subscribe(() => {
      this.checkRouteAndFetch();
    });
  }

  ngOnDestroy() {
    if (this.cy) {
      this.cy.destroy();
    }
    if (this.routerSubscription) {
      this.routerSubscription.unsubscribe();
    }
  }

  checkRouteAndFetch() {
    if (this.router.url.includes('/schema')) {
      this.currentMode = 'schema';
    } else if (this.router.url.includes('/vulnerability-paths')) {
      this.currentMode = 'vulnerability-paths';
    } else if (this.router.url.includes('/longest-paths')) {
      this.currentMode = 'longest-paths';
    } else if (this.router.url.includes('/shortest-paths')) {
      this.currentMode = 'shortest-paths';
    } else {
      this.currentMode = 'full';
    }
    this.fetchAndRenderGraph();
  }

  onModeChange(event: Event) {
    const select = event.target as HTMLSelectElement;
    const mode = select.value;
    if (mode === 'vulnerability-paths') {
      this.router.navigate(['/vulnerability-paths']);
    } else if (mode === 'longest-paths') {
      this.router.navigate(['/longest-paths']);
    } else if (mode === 'shortest-paths') {
      this.router.navigate(['/shortest-paths']);
    } else if (mode === 'full') {
      this.router.navigate(['/dashboard']);
    }
  }

  navigateToSchema() {
    this.router.navigate(['/schema']);
  }

  fetchAndRenderGraph() {
    if (!isPlatformBrowser(this.platformId)) {
      return; // Do not fetch graph data during SSR
    }

    this.isLoading = true;
    this.deselectNode(); // clear selection on load

    let graphObservable;
    if (this.currentMode === 'schema') {
      graphObservable = this.graphService.getSchema();
    } else if (this.currentMode === 'vulnerability-paths') {
      graphObservable = this.graphService.getVulnerabilityPaths();
    } else if (this.currentMode === 'longest-paths') {
      graphObservable = this.graphService.getLongestPaths();
    } else if (this.currentMode === 'shortest-paths') {
      graphObservable = this.graphService.getShortestPaths();
    } else {
      graphObservable = this.graphService.getFullGraph();
    }

    graphObservable.subscribe({
      next: (response) => {
        this.totalNodes = response.total_nodes || (response.nodes ? response.nodes.length : 0);
        this.totalEdges = response.total_edges || (response.edges ? response.edges.length : 0);
        this.initializeCytoscape(response);
        setTimeout(() => {
          this.isLoading = false;
          this.cdr.detectChanges();
        }, 50);
      },
      error: (err) => {
        console.error(`Failed to load ${this.currentMode} graph data:`, err);
        if (err.status === 401 || err.status === 403) {
          this.router.navigate(['/login']);
        }
        this.isLoading = false;
        this.cdr.detectChanges();
      }
    });
  }

  initializeCytoscape(data: any) {
    const cyElements: any[] = [];
    this.nodeMap.clear();

    // Map Nodes
    if (data.nodes) {
      data.nodes.forEach((node: any) => {
        this.nodeMap.set(node.id, node); // store exact neo4j node structure
        const type = node.labels ? node.labels[0] : 'Unknown';
        
        // Assign dynamic color for this label explicitly
        if (!this.labelColorMap.has(type)) {
          const colorIdx = this.labelColorMap.size % this.colorPalette.length;
          this.labelColorMap.set(type, this.colorPalette[colorIdx]);
        }
        
        cyElements.push({
          group: 'nodes',
          data: {
            id: node.id,
            label: this.getNodeDisplayLabel(node),
            type: type,
            color: this.labelColorMap.get(type),
            properties: node.properties || {},
            labels: node.labels || []
          }
        });
      });
    }

    // Map Edges
    if (data.edges) {
      data.edges.forEach((edge: any) => {
        cyElements.push({
          group: 'edges',
          data: {
            id: `${edge.source}-${edge.type}-${edge.target}`,
            source: edge.source,
            target: edge.target,
            label: edge.type,
            properties: edge.properties || {}
          }
        });
      });
    }

    this.cy = cytoscape({
      container: document.getElementById('cy'), // container to render in
      elements: cyElements,

      style: [
        {
          selector: 'node',
          style: {
            'width': 35,
            'height': 35,
            'shape': 'ellipse',
            'background-color': 'data(color)', 
            'border-width': 0,
            'label': 'data(label)',
            'text-valign': 'center',
            'text-halign': 'center',
            'font-size': '8px',
            'color': '#fff',
            'text-wrap': 'wrap',
            'text-max-width': '30px'
          }
        },
        {
          selector: 'edge',
          style: {
            'width': 0.5,
            'line-color': '#cbd5e1', // slate-300
            'curve-style': 'straight',
            'target-arrow-shape': 'triangle',
            'target-arrow-color': '#cbd5e1',
            'arrow-scale': 1,
            'label': 'data(label)',
            'font-size': '6px',
            'color': '#9ca3af',
            'text-rotation': 'autorotate',
            'text-margin-y': -5
          }
        },
        {
          selector: ':selected',
          style: {
            'border-width': 3,
            'border-color': '#facc15',
            'width': 16,
            'height': 16
          }
        }
      ],

      layout: {
        name: 'cose',
        idealEdgeLength: 150,
        nodeOverlap: 20,
        refresh: 20,
        fit: true,
        padding: 50,
        randomize: true,
        componentSpacing: 250,
        nodeRepulsion: 800000,
        edgeElasticity: 100,
        nestingFactor: 1.2,
        gravity: 80,
        numIter: 2000,
        initialTemp: 200,
        coolingFactor: 0.95,
        minTemp: 1.0
      }
    });

    // Event Listeners
    this.cy.on('tap', 'node', (evt) => {
      const cyNodeId = evt.target.id();
      this.ngZone.run(() => {
        // Look up the exact node we saved from the JSON response
        const fullNode = this.nodeMap.get(cyNodeId);

        if (fullNode) {
          this.selectedNode = fullNode;
        } else {
          // Fallback if missing from map (should not happen for nodes)
          this.selectedNode = {
            id: cyNodeId,
            labels: evt.target.data('labels') || [],
            properties: evt.target.data('properties') || {}
          };
        }
        this.selectedEdge = null; // Clear edge selection

        // Force the changes to apply immediately
        this.cdr.detectChanges();
      });
    });

    this.cy.on('tap', 'edge', (evt) => {
      const cyEdge = evt.target;
      this.ngZone.run(() => {
        const sourceId = cyEdge.data('source');
        const targetId = cyEdge.data('target');
        const sourceNode = this.nodeMap.get(sourceId);
        const targetNode = this.nodeMap.get(targetId);

        this.selectedNode = null; // Clear node selection
        this.selectedEdge = {
          id: cyEdge.id(),
          type: cyEdge.data('label'),
          source: {
            id: sourceId,
            name: sourceNode ? this.getNodeDisplayLabel(sourceNode) : sourceId
          },
          target: {
            id: targetId,
            name: targetNode ? this.getNodeDisplayLabel(targetNode) : targetId
          },
          properties: cyEdge.data('properties') || {}
        };
        this.cdr.detectChanges();
      });
    });

    this.cy.on('tap', (evt) => {
      if (evt.target === this.cy) {
        this.ngZone.run(() => {
          this.deselectNode();
          this.cdr.detectChanges();
        });
      }
    });
  }

  deselectNode() {
    this.selectedNode = null;
    this.selectedEdge = null;
    if (this.cy) {
      this.cy.elements().unselect();
    }
  }

  // Helpers

  getNodeDisplayLabel(node: any): string {
    const props = node.properties || {};

    // Look for any property key containing "name" (e.g. role_name, username, hostname)
    const nameKey = Object.keys(props).find(key => key.toLowerCase().includes('name'));
    if (nameKey) {
      return props[nameKey];
    }

    // Fallbacks
    if (props.credential_id) return props.credential_id;
    if (node.labels && node.labels.length > 0) return node.labels[0]; // best for schema nodes
    return node.id ? node.id.toString().substring(0, 8) : 'Unknown';
  }

  getObjectKeys(obj: any): string[] {
    return obj ? Object.keys(obj) : [];
  }

  formatKey(key: string): string {
    return key.replace(/_/g, ' ');
  }
}
