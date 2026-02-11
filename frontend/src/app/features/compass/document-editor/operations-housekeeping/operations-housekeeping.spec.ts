import { ComponentFixture, TestBed } from '@angular/core/testing';

import { OperationsHousekeeping } from './operations-housekeeping';

describe('OperationsHousekeeping', () => {
  let component: OperationsHousekeeping;
  let fixture: ComponentFixture<OperationsHousekeeping>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [OperationsHousekeeping]
    })
    .compileComponents();

    fixture = TestBed.createComponent(OperationsHousekeeping);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
