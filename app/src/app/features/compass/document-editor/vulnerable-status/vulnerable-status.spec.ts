import { ComponentFixture, TestBed } from '@angular/core/testing';

import { VulnerableStatus } from './vulnerable-status';

describe('VulnerableStatus', () => {
  let component: VulnerableStatus;
  let fixture: ComponentFixture<VulnerableStatus>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [VulnerableStatus]
    })
    .compileComponents();

    fixture = TestBed.createComponent(VulnerableStatus);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
