import { ChangeDetectionStrategy, Component, Input, OnInit, ViewEncapsulation } from '@angular/core';
import { BadgeModule } from 'primeng/badge';

@Component({
	selector: 'app-badge',
	imports: [
		BadgeModule,
	],
	templateUrl: './badge.component.html',
	styleUrl: './badge.component.scss',
	encapsulation: ViewEncapsulation.None,
	changeDetection: ChangeDetectionStrategy.OnPush,
})
export class BadgeComponent implements OnInit {
	@Input() type: "redtail" | "schwab" | "orion" | "" = "";
	@Input() value: string = "";

	ngOnInit(): void {
		switch(this.type) {
			case "redtail":
				this.value = "Redtail";
				break;
			case "schwab":
				this.value = "Schwab";
				break;
			case "orion": 
				this.value = "Orion";
				break;
		}
	}

}
